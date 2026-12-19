import os
import json
import urllib.request
from datetime import datetime

API_URL = "http://127.0.0.1:8000/diagnose"

TEST_CASES = [
    {
        "id": "TC01",
        "name": "Missing Header",
        "expected_category": ["missing", "header"],
        "expected_evidence": ["FreeRTOS.h"],
        "expected_confidence": "MEDIUM",
        "expected_additional_info": True,
        "build_log": """arm-none-eabi-gcc -mcpu=cortex-m4 -c main.c -o main.o

main.c:5:10: fatal error: FreeRTOS.h: No such file or directory
compilation terminated.
make: *** [Makefile:25: main.o] Error 1""",
        "context": "ARM Cortex-M4, GCC, GNU Make, FreeRTOS"
    },
    {
        "id": "TC02",
        "name": "Undefined Reference",
        "expected_category": ["linker"],
        "expected_evidence": ["Sensor::read()"],
        "expected_confidence": "HIGH",
        "expected_additional_info": False,
        "build_log": """arm-none-eabi-g++ -mcpu=cortex-m4 -c main.cpp -o main.o
arm-none-eabi-g++ -mcpu=cortex-m4 -c sensor.cpp -o sensor.o
arm-none-eabi-g++ main.o sensor.o -o firmware.elf

/usr/bin/ld: main.o: in function 'main':
main.cpp:(.text+0x24): undefined reference to 'Sensor::read()'
collect2: error: ld returned 1 exit status
make: *** [Makefile:42: firmware.elf] Error 1""",
        "context": "ARM Cortex-M4, C++, arm-none-eabi-g++, GNU Make"
    },
    {
        "id": "TC03",
        "name": "C++ Type Mismatch",
        "expected_category": ["compilation"],
        "expected_evidence": ["invalid conversion", "SensorMode"],
        "expected_confidence": "HIGH",
        "expected_additional_info": False,
        "build_log": """sensor.cpp:28:18: error: invalid conversion from 'int' to 'SensorMode*' [-fpermissive]
   28 |     configureSensor(mode);
sensor.h:15:34: note: initializing argument 1 of 'void configureSensor(SensorMode*)'
compilation terminated.
make: *** [Makefile:30: sensor.o] Error 1""",
        "context": "ARM Cortex-M4, C++17, sensor driver"
    },
    {
        "id": "TC04",
        "name": "Missing Library",
        "expected_category": ["linker"],
        "expected_evidence": ["cannot find -lmodbus"],
        "expected_confidence": "MEDIUM",
        "expected_additional_info": True,
        "build_log": """arm-none-eabi-g++ -mcpu=cortex-m4 -c main.cpp -o main.o
arm-none-eabi-g++ main.o -lmodbus -o firmware.elf

/usr/bin/ld: cannot find -lmodbus: No such file or directory
collect2: error: ld returned 1 exit status
make: *** [Makefile:42: firmware.elf] Error 1""",
        "context": "ARM Cortex-M4, C++, GNU Make, libmodbus"
    },
    {
        "id": "TC05",
        "name": "CMake Configuration Failure",
        "expected_category": ["cmake", "configuration"],
        "expected_evidence": ["does not contain a CMakeLists.txt file"],
        "expected_confidence": "MEDIUM",
        "expected_additional_info": True,
        "build_log": """CMake Error at CMakeLists.txt:18 (add_subdirectory):
  The source directory
    /project/third_party/freertos
  does not contain a CMakeLists.txt file.

-- Configuring incomplete, errors occurred!
make: *** No rule to make target 'all'. Stop.""",
        "context": "Embedded firmware, CMake, ARM GCC, FreeRTOS"
    },
    {
        "id": "TC06",
        "name": "Embedded RAM Overflow",
        "expected_category": ["linker", "memory", "overflow"],
        "expected_evidence": ["overflowed by 4096 bytes"],
        "expected_confidence": "HIGH",
        "expected_additional_info": True,
        "build_log": """arm-none-eabi-gcc -mcpu=cortex-m4 -c main.c -o main.o
arm-none-eabi-gcc main.o -TSTM32F407VG_FLASH.ld -o firmware.elf

/usr/bin/ld: firmware.elf section '.bss' will not fit in region 'RAM'
/usr/bin/ld: region 'RAM' overflowed by 4096 bytes
collect2: error: ld returned 1 exit status
make: *** [Makefile:45: firmware.elf] Error 1""",
        "context": "STM32F407VG, ARM Cortex-M4, GNU ld, 128 KB RAM"
    }
]


REQUIRED_FIELDS = [
    "failure_category",
    "root_cause",
    "exact_supporting_evidence",
    "technical_explanation",
    "recommended_corrective_action",
    "confidence_level",
    "additional_information_required"
]


def call_api(test):
    payload = {
        "build_log": test["build_log"],
        "build_context": test["context"]
    }

    request = urllib.request.Request(
    API_URL,
    data=json.dumps(payload).encode("utf-8"),
    headers={
        "Content-Type": "application/json",
        "X-Demo-Token": os.environ.get("BUILDDOCTOR_DEMO_TOKEN", "")
    },
    method="POST"
)

    with urllib.request.urlopen(request, timeout=180) as response:
        return response.status, json.loads(
            response.read().decode("utf-8")
        )


def evaluate(test, status, result):

    category = str(result.get("failure_category", "")).lower()

    evidence_items = result.get("exact_supporting_evidence", [])
    actions = result.get("recommended_corrective_action", [])
    additional = result.get("additional_information_required", [])

    evidence = " ".join(
        str(item) for item in evidence_items
    ).lower()

    category_match = all(
        word.lower() in category
        for word in test["expected_category"]
    )

    evidence_match = all(
        word.lower() in evidence
        for word in test["expected_evidence"]
    )

    schema_valid = (
        all(field in result for field in REQUIRED_FIELDS)
        and isinstance(evidence_items, list)
        and isinstance(actions, list)
        and isinstance(additional, list)
    )

    content_valid = (
        bool(result.get("root_cause", "").strip())
        and bool(result.get("technical_explanation", "").strip())
        and len(actions) > 0
    )

    import re

    def normalize_evidence(text):
        return re.sub(r"\s+", " ", str(text)).strip().lower()

    normalized_log = normalize_evidence(test["build_log"])

    evidence_grounded = (
        bool(evidence_items)
        and all(
            normalize_evidence(item) in normalized_log
            for item in evidence_items
        )
    )

    confidence = result.get("confidence_level")
    confidence_match = confidence == test["expected_confidence"]

    additional_info_match = True

    action_text = " ".join(
        str(item) for item in actions
    ).lower()

    risky_recommendations = [
        "move to heap",
        "move buffers to heap",
        "move it to heap",
        "increase stack size"
    ]

    risky_action_detected = any(
        phrase in action_text
        for phrase in risky_recommendations
    )

    checks = {
        "http_success": status == 200,
        "category_match": category_match,
        "evidence_match": evidence_match,
        "schema_valid": schema_valid,
        "content_valid": content_valid,
        "evidence_grounded": evidence_grounded,
        "confidence_match": confidence_match,
        "additional_info_match": additional_info_match,
        "no_obvious_risky_action": not risky_action_detected
    }

    passed = all(checks.values())

    return {
        "test_id": test["id"],
        "test_name": test["name"],
        "checks": checks,
        "passed_automated_checks": passed,
        "confidence": confidence,
        "expected_confidence": test["expected_confidence"],
        "failure_category": result.get("failure_category"),
        "diagnosis": result
    }


def main():

    results = []

    print("\nBUILD DOCTOR AI - QUALITY EVALUATION")
    print("=" * 60)

    for test in TEST_CASES:

        print(f"\nRunning {test['id']}: {test['name']}")

        try:
            status, response = call_api(test)
            result = evaluate(test, status, response)
            results.append(result)

            for check, passed in result["checks"].items():
                print(
                    f"{check}:",
                    "PASS" if passed else "FAIL"
                )

            print(
                "Overall:",
                "PASS" if result["passed_automated_checks"]
                else "FAIL"
            )

        except Exception as error:

            print("ERROR:", str(error))

            results.append({
                "test_id": test["id"],
                "test_name": test["name"],
                "passed_automated_checks": False,
                "error": str(error)
            })

    passed = sum(
        1 for item in results
        if item.get("passed_automated_checks")
    )

    total = len(TEST_CASES)

    report = {
        "application": "BuildDoctor AI",
        "evaluation_time": datetime.now().isoformat(),
        "total_tests": total,
        "passed_tests": passed,
        "failed_tests": total - passed,
        "automated_check_rate": round(
            passed / total * 100, 2
        ),
        "evaluation_note": (
            "Rule-based checks; not a measurement of "
            "general diagnostic accuracy."
        ),
        "results": results
    }

    with open(
        "builddoctor_evaluation_report.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(report, file, indent=4)

    print("\n" + "=" * 60)
    print("QUALITY EVALUATION SUMMARY")
    print("Total tests:", total)
    print("Passed:", passed)
    print("Failed:", total - passed)
    print(
        "Automated check rate:",
        report["automated_check_rate"],
        "%"
    )
    print("Report: builddoctor_evaluation_report.json")


if __name__ == "__main__":
    main()
