"""Material definitions retain physical meaning across composition and report exports."""

from __future__ import annotations

import json
from dataclasses import FrozenInstanceError

import pytest

from common_geometry import units as u
from common_geometry.exceptions import InvalidGeometryError
from common_geometry.materials import (
    Composition,
    CompositionComponent,
    MaterialDefinition,
    MaterialState,
    MechanicalProperties,
    ModellingReference,
    ThermalProperties,
)


def test_mixed_composition_preserves_nested_isotopics_and_bases() -> None:
    """Keep isotope enrichment distinct from the mass fractions of a bulk mixture."""
    enrichment = Composition(
        basis="atom",
        components=(
            CompositionComponent("U-235", "isotope", 0.05),
            CompositionComponent("U-238", "isotope", 0.95),
        ),
    )
    material = MaterialDefinition(
        id="mixture",
        density=5 * u.g / u.cm**3,
        composition=Composition(
            basis="mass",
            components=(
                CompositionComponent("U", "element", 0.6, composition=enrichment),
                CompositionComponent("O-16", "isotope", 0.1),
                CompositionComponent("H2O", "compound", 0.3),
            ),
        ),
    )
    data = json.loads(json.dumps(material.to_dict(), allow_nan=False))
    assert data["composition"]["basis"] == "mass"
    uranium, oxygen, water = data["composition"]["components"]
    assert uranium["composition"]["basis"] == "atom"
    assert uranium["composition"]["components"][0]["name"] == "U-235"
    assert uranium["composition"]["components"][0]["fraction"] == pytest.approx(0.05)
    assert oxygen["kind"] == "isotope"
    assert water["name"] == "H2O"


@pytest.mark.parametrize("fraction", [-0.1, 0, 1.1, float("nan"), float("inf"), True])
def test_invalid_fractions_are_rejected(fraction: float) -> None:
    """Reject unphysical or non-numeric fractions before exporting a material."""
    with pytest.raises(InvalidGeometryError, match="fraction"):
        CompositionComponent("Fe", "element", fraction)


def test_invalid_mixtures_are_rejected_without_silent_normalization() -> None:
    """Require a complete unique composition with an unambiguous fraction basis."""
    iron = CompositionComponent("Fe", "element", 0.6)
    with pytest.raises(InvalidGeometryError, match="sum to one"):
        Composition(basis="mass", components=(iron,))
    with pytest.raises(InvalidGeometryError, match="duplicate"):
        Composition(basis="mass", components=(iron, iron))
    with pytest.raises(InvalidGeometryError, match="contain"):
        Composition(basis="mass", components=())
    with pytest.raises(InvalidGeometryError, match="compound fractions"):
        Composition(basis="atom", components=(CompositionComponent("H2O", "compound", 1),))
    with pytest.raises(InvalidGeometryError, match="isotope"):
        CompositionComponent(
            "Fe-56",
            "isotope",
            1,
            composition=Composition(
                basis="mass", components=(CompositionComponent("Fe", "element", 1),)
            ),
        )


def test_property_groups_and_library_reference_retain_units() -> None:
    """Preserve condition-dependent values and separate physical data from solver identity."""
    material = MaterialDefinition(
        id="steel",
        name="Illustrative steel",
        density=7850 * u.kg / u.m**3,
        reference_state=MaterialState(temperature=u.Quantity(20, u.degC), pressure=1 * u.atm),
        state="solid",
        mechanical=MechanicalProperties(
            elastic_modulus=210 * u.GPa, poisson_ratio=0.3 * u.dimensionless
        ),
        thermal=ThermalProperties(conductivity=50 * u.W / u.m / u.K),
        modelling=(
            ModellingReference(
                code="solver",
                name="steel_card",
                library="project-materials",
                library_version="2",
                model="linear-elastic",
                options={"region": "body"},
            ),
        ),
    )
    data = material.to_dict()
    assert data["reference_state"]["temperature"] == {"value": 20, "unit": "degree_Celsius"}
    assert data["mechanical"]["elastic_modulus"] == {"value": 210, "unit": "gigapascal"}
    assert data["modelling"][0]["library_version"] == "2"
    assert data["modelling"][0]["options"] == {"region": "body"}


def test_named_and_legacy_density_cannot_disagree() -> None:
    """Reject ambiguity while accepting equivalent values authored in different units."""
    material = MaterialDefinition(
        id="steel",
        density=7850 * u.kg / u.m**3,
        properties={"density": 7.85 * u.g / u.cm**3},
    )
    assert material.resolved_density is material.density
    with pytest.raises(InvalidGeometryError, match="conflicts"):
        MaterialDefinition(
            id="steel",
            density=1 * u.kg / u.m**3,
            properties={"density": 7.85 * u.g / u.cm**3},
        )
    assert MaterialDefinition(id="unknown").resolved_density is None


def test_invalid_dimensions_and_ranges_fail_at_authored_fields() -> None:
    """Reject dimensions, non-finite values, and invalid state at construction."""
    with pytest.raises(InvalidGeometryError, match="density"):
        MaterialDefinition(id="bad", density=1 * u.mm)
    with pytest.raises(InvalidGeometryError, match="temperature"):
        MaterialState(temperature=-1 * u.K)
    with pytest.raises(InvalidGeometryError, match="finite"):
        MaterialState(pressure=float("inf") * u.Pa)
    with pytest.raises(InvalidGeometryError, match="Poisson"):
        MechanicalProperties(poisson_ratio=0.6 * u.dimensionless)
    with pytest.raises(InvalidGeometryError, match="conductivity"):
        ThermalProperties(conductivity=1 * u.kg)


def test_records_snapshot_mutable_input_containers() -> None:
    """Subsequent edits to caller dictionaries must not change a declared material."""
    properties = {"conductivity": 10 * u.W / u.m / u.K}
    options = {"suffix": "example"}
    reference = ModellingReference(code="code", name="card", library="lib", options=options)
    material = MaterialDefinition(id="material", properties=properties, modelling=(reference,))
    properties.clear()
    options.clear()
    assert "conductivity" in material.properties
    assert reference.options["suffix"] == "example"
    with pytest.raises(FrozenInstanceError):
        material.name = "changed"  # type: ignore[misc] # ty: ignore[invalid-assignment]


def test_extension_quantities_must_be_finite_scalars() -> None:
    """Fail clearly before JSON serialization for unsupported extension values."""
    material = MaterialDefinition(id="bad", properties={"extension": u.Quantity([1, 2], "m")})
    with pytest.raises(InvalidGeometryError, match="scalar"):
        material.to_dict()


def test_initial_and_reference_states_retain_independent_values() -> None:
    """Keep model-dependent initial conditions separate from reference and nominal density."""
    material = MaterialDefinition(
        id="eos-example",
        density=8000 * u.kg / u.m**3,
        initial_state=MaterialState(
            density=8800 * u.kg / u.m**3,
            temperature=400 * u.K,
            pressure=2 * u.GPa,
            specific_internal_energy=-10 * u.kJ / u.kg,
            compression=0.1 * u.dimensionless,
            compression_convention="rho/rho_ref - 1",
        ),
        reference_state=MaterialState(
            density=8000 * u.kg / u.m**3,
            temperature=300 * u.K,
            pressure=0 * u.Pa,
            specific_internal_energy=0 * u.J / u.kg,
            compression=0 * u.dimensionless,
            compression_convention="rho/rho_ref - 1",
        ),
    )
    data = json.loads(json.dumps(material.to_dict(), allow_nan=False))
    assert data["initial_state"]["density"]["value"] == pytest.approx(8800)
    assert data["reference_state"]["density"]["value"] == pytest.approx(8000)
    assert data["initial_state"]["specific_internal_energy"] == {
        "value": -10,
        "unit": "kilojoule / kilogram",
    }
    assert data["initial_state"]["compression_convention"] == "rho/rho_ref - 1"
    assert data["reference_state"]["compression"]["value"] == 0
    assert material.resolved_density == material.density


def test_library_backed_material_preserves_explicit_nulls() -> None:
    """Leave unresolved physical values null without resolving a library or inventing data."""
    material = MaterialDefinition(
        id="library-backed",
        name=None,
        density=None,
        composition=None,
        initial_state=MaterialState(
            density=None,
            temperature=None,
            pressure=None,
            specific_internal_energy=None,
            compression=None,
        ),
        reference_state=None,
        mechanical=MechanicalProperties(elastic_modulus=None),
        thermal=None,
        properties={"density": None, "electrical_conductivity": None},
        modelling=(ModellingReference(code="solver", name="card", library="unavailable-library"),),
    )
    data = json.loads(json.dumps(material.to_dict(), allow_nan=False))
    assert material.resolved_density is None
    assert data["density"] is None
    assert data["initial_state"]["specific_internal_energy"] is None
    assert data["reference_state"] is None
    assert data["composition"] is None
    assert data["mechanical"]["elastic_modulus"] is None
    assert data["properties"] == {"density": None, "electrical_conductivity": None}
    assert data["modelling"][0]["library"] == "unavailable-library"
    assert (
        MaterialDefinition(
            id="known", density=1 * u.kg / u.m**3, properties={"density": None}
        ).resolved_density
        is not None
    )


def test_state_energy_and_compression_require_dimensions_and_convention() -> None:
    """Reject total energy or ambiguous compression while allowing signed EOS coordinates."""
    with pytest.raises(InvalidGeometryError, match="specific_internal_energy"):
        MaterialState(specific_internal_energy=1 * u.J)
    with pytest.raises(InvalidGeometryError, match="finite"):
        MaterialState(specific_internal_energy=float("nan") * u.J / u.kg)
    with pytest.raises(InvalidGeometryError, match="compression_convention"):
        MaterialState(compression=0 * u.dimensionless)
    with pytest.raises(InvalidGeometryError, match="compression"):
        MaterialState(compression=1 * u.Pa, compression_convention="rho/rho_ref")
    signed = MaterialState(
        compression=-0.1 * u.dimensionless, compression_convention="rho/rho_ref - 1"
    )
    assert signed.compression is not None
