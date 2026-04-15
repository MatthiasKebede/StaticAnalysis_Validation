import json
from pathlib import Path

# 表格数据
data = [
    ("avrora", 8737, 75607, 10838, 12643, 4295, 63214),
    ("batik", 11858, 108021, 25244, 29378, 10671, 173500),
    ("eclipse", 10134, 92150, 6033, 15992, 3982, 119420),
    ("fop", 12871, 114539, 47951, 49629, 30197, 365897),
    ("h2", 10712, 113706, 27442, 21343, 9769, 155903),
    ("jython", 14190, 131466, 58678, 46514, 32536, 6816137),
    ("luindex", 8433, 77106, 9549, 16994, 5410, 97088),
    ("lusearch", 8433, 77106, 9549, 8719, 397, 47689),
    ("pmd", 9954, 94720, 28425, 24918, 14214, 210710),
    ("sunflow", 7399, 69888, 4759, 16626, 1325, 85458),
    ("tomcat", 8433, 77106, 9549, 9486, 295, 50871),
    ("tradebeans", 9954, 94720, 28425, 10330, 295, 57408),
    ("tradesoap", 9954, 94720, 28425, 10330, 295, 57408),
    ("xalan", 10841, 104690, 21333, 15062, 6036, 89302),
]

# 定义输出目录
output_directory = "output_jsons/info"
Path(output_directory).mkdir(parents=True, exist_ok=True)

# 转换并保存为 JSON 文件
for row in data:
    benchmark, classes, methods, app_methods, reach_methods, reach_app_methods, call_edges = row
    
    # 创建字典
    benchmark_data = {
        "benchmark": benchmark,
        "classes": classes,
        "methods": methods,
        "app-methods": app_methods,
        "reach-methods": reach_methods,
        "reach-app-methods": reach_app_methods,
        "call-edges": call_edges
    }
    
    # 构建文件路径
    file_name = f"{benchmark}-info.json"
    file_path = Path(output_directory) / file_name
    
    # 保存为 JSON 文件
    with open(file_path, "w") as json_file:
        json.dump(benchmark_data, json_file, indent=4)

print(f"JSON files have been created in {output_directory}.")
