from config.projects import PROJECTS


def test_smartledger_config_exists() -> None:
    project = PROJECTS["smartledger"]
    assert project.name == "SmartLedger AI Auditor"
    assert project.action_table_name == "SmartLedger AI Auditor"
    assert [item.key for item in project.inputs] == ["receipt_image"]
    assert [item.key for item in project.outputs] == [
        "vendor_details",
        "financial_summary",
        "expense_category",
        "audit_verdict",
        "financial_health",
        "LDHN_tax_relief",
    ]
