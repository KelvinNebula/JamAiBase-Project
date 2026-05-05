from config.projects import PROJECTS


def test_talentstream_config_exists() -> None:
    project = PROJECTS["talentstream"]
    assert "Resume Auditor" in project.name
    assert project.project_id == "proj_113f6d4c79d992b8671fad0a"
    assert project.action_table_name == "TalentStream AI"
    assert [item.key for item in project.inputs] == ["resume_source", "target_jd"]
    assert [item.key for item in project.outputs] == [
        "parsed_skills",
        "match_analysis",
        "talent_score",
        "interview_guide",
    ]
