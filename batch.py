import json
import pathlib
from extract import extract

def run(folder: str = "samples") -> None:
    results =[]

    for path in sorted(pathlib.Path(folder).glob("*.txt")):
        result = extract(path.read_text())
        result["source"] = path.name
        results.append(result)
        if result["ok"]:
            status = "ok"
        else:
            status ="FAILED"
        print(f"{path.name}: {status} after {result['attempts']} attempt(s)")

    pathlib.Path("results.json").write_text(json.dumps(results, indent=2))
    print(f"\nWrote {len(results)} results to results.json")


if __name__ == "__main__":
    run()
