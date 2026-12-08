"""Write a portable report from synthetic farm-budget inputs."""
from pathlib import Path
from agrofinbr import stress_test, scenario_html

rows = stress_test(1000, 120, 75, 20000)
path = Path("cenarios_exemplo.html")
path.write_text(scenario_html(rows), encoding="utf-8")
print("Report saved:", path)
