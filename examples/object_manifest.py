"""Export names, hierarchy, measured geometry, materials, and masses to CSV and JSON."""

import argparse
from pathlib import Path

from common_geometry import Assembly, Box, Sphere
from common_geometry import units as u
from common_geometry.backends import Build123dBackend
from common_geometry.materials import MaterialDefinition
from common_geometry.reporting import build_manifest

steel = MaterialDefinition(
    id="steel-s355",
    name="S355 steel",
    properties={"density": 7.85 * u.g / u.cm**3, "elastic_modulus": 210 * u.GPa},
    source_uri="urn:example:materials:S355",
    source_version="rev-4",
)
acetal = MaterialDefinition(
    id="acetal",
    name="Acetal",
    properties={"density": 1410 * u.kg / u.m**3},
)

block = Box(
    length=1,
    width=1,
    height=1,
    units=u.cm,
    id="block",
    metadata={"name": "Mounting block", "material_id": steel.id},
)
ball = Sphere(
    radius=3 * u.mm,
    id="ball",
    metadata={"name": "Acetal ball", "material_id": acetal.id},
)
payload = Assembly(
    id="payload",
    children=[
        block.instance(id="block-001", tag="base"),
        ball.instance(id="ball-001", tag="ball", position=(20 * u.mm, 0, 0)),
    ],
)
model = Assembly(
    id="machine",
    children=[payload.instance(id="payload-001", tag="module-a", position=(0, 20 * u.mm, 0))],
)


def main() -> None:
    """Build the assembly and write reports to the requested directory."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path("build/manifests"))
    parser.add_argument("--dataframe", action="store_true", help="Also print a pandas DataFrame")
    args = parser.parse_args()

    result = Build123dBackend().evaluate(model)
    manifest = build_manifest(result, materials=[steel, acetal])
    args.output_dir.mkdir(parents=True, exist_ok=True)
    print(manifest.write_csv(args.output_dir / "object-manifest.csv"))
    print(manifest.write_json(args.output_dir / "object-manifest.json"))
    print(manifest.to_csv(), end="")
    print(
        f"Total mass: {manifest.total_mass.to(u.g):.6f}"
        if manifest.total_mass is not None
        else "Total mass: unknown"
    )
    if args.dataframe:
        print(manifest.to_dataframe().to_string(index=False))


if __name__ == "__main__":
    main()
