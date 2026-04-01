from pathlib import Path

from app.engine import run_engine
from app.workflows.router import route_request


def test_route_entra_request():
    result = route_request("How do I implement MFA in Entra for admins?")
    assert result.selected_profile == "entra_mfa"
    assert result.confidence > 0.3


def test_route_incident_logs_by_path():
    result = route_request("", input_paths=[Path("/tmp/signins.log")])
    assert result.selected_profile == "incident_response"


def test_run_engine_local_result(tmp_path):
    result = run_engine(user_input="Make a nice npm web app with TypeScript and JavaScript", output_dir=tmp_path)
    assert result["selected_mode"] == "web_app_builder"
    assert result["status"] in {"completed", "degraded"}
    assert "final_summary" in result
