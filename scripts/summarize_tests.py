"""Join checked-in test cases with observed JUnit outcomes."""
import re
from pathlib import Path
from xml.etree import ElementTree


def main():
    root = Path(__file__).resolve().parent.parent
    junit = root / "evidence/test-results/junit.xml"
    cases = {}
    for case in ElementTree.parse(junit).iter("testcase"):
        test_id = re.match(r"test_(T\d+)_", case.attrib["name"]).group(1)
        cases[test_id] = (
            "FAIL" if case.find("failure") is not None or case.find("error") is not None else
            "NOT RUN" if case.find("skipped") is not None else "PASS"
        )
    plan = (root / "docs/test-plan.md").read_text(encoding="utf-8")
    output = [
        "# Security test results", "",
        f"{len(cases)} collected, {list(cases.values()).count('PASS')} PASS, "
        f"{list(cases.values()).count('FAIL')} FAIL, {list(cases.values()).count('NOT RUN')} NOT RUN.",
        "", "See [scope and preconditions](test-plan.md) and the [console output]"
        "(../evidence/test-results/pytest.txt). Rows report the assertions actually executed.", "",
        "| ID | Preconditions | Actor / role | Request / action | Expected result | Actual result | Status | Evidence |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for line in plan.splitlines():
        if not re.match(r"\| T\d+ \|", line):
            continue
        case = line.split("|")[1].strip()
        status = cases.get(case, "NOT RUN")
        actual = {"PASS": "Expected checks passed", "FAIL": "Assertion or setup failed",
                  "NOT RUN": "No executed result"}[status]
        output.append(f"{line} {actual} | {status} | [JUnit](../evidence/test-results/junit.xml) |")
    output.extend(["", "T18 and T19 results cover the safe input variants in the test plan. "
                   "The assignment's literal injection-string and executable script inputs remain unexecuted."])
    (root / "docs/test-results.md").write_text("\n".join(output) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
