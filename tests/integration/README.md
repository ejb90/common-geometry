# Integration tests

Place real-kernel tests here and mark them with `pytest.mark.cad` or `pytest.mark.mesh`.
Core CI should run without optional native dependencies; dedicated jobs will install and
pin complete CAD and meshing environments.
