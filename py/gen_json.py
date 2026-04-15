import os
import json
import re
import json
import argparse
from variation import standard_deviation

from common import *

parser = argparse.ArgumentParser(description="A simple argument parsing example.")

parser.add_argument('-id', '--id', type=str, help='report id', required=True)
parser.add_argument('-dir', '--dir', type=str, help='stat dir', required=False, default='stats')
parser.add_argument('-debug', '--debug', type=bool, help='debug')


args = parser.parse_args()
ARG_ID = args.id
# ARG_STAT_DIR = args.dir
debug_flag = args.debug

KEY_MEM = 'Mem'
KEY_TIME = 'Time'
KEY_STATS = "stats"
KEY_AVG_TIME = "Avg_Time"
KEY_AVG_MEM = "Avg_Mem"
KEY_StdDev_MEM = "Mem_StdDev"
KEY_StdDev_TIME = "Time_StdDev"
KEY_CV_MEM = "Mem_CV"
KEY_CV_TIME = "Time_CV"
KEY_CEDGE_PORTIONS = "CEdgePortions"


def remove_meta_info(unit):
    def replace_txts(line: str):
        return line.replace('VmrssInMB', '#Mem').replace('AnalysisTime', '#Time')
    # 找到 ">>" 行，并删除该行及其后，直到第一个空行
    lines = unit.splitlines()
    result = []
    skip = False

    for line in lines:
        if skip:
            if line.strip() == "":  # 遇到空行后停止删除
                skip = False
            continue
        
        if line.startswith("#Symbol ="):  # 找到 ">>" 行，开始跳过直到空行
            skip = True
            continue
        
        # 如果不是跳过的部分，保留该行
        line = replace_txts(line)
        result.append(line)

    # 返回处理后的字符串
    return "\n".join(result)

def process_unit(unit, entries):
    lines = unit.strip().splitlines()
    stats = {}
    times = []
    mems = []

    # Parse new entry
    parts = lines[0].split(">>")[1].strip().split()
    algo = parts[0]
    path = parts[1]
    bench, suffix = re.match(r".*/(.+)\.(.+)", path).groups()


    def store_stats(file_key, stats):
        if file_key not in entries:
            entries[file_key] = {
                "algo": algo,
                "bench": bench,
                "suffix": suffix,
                "path": path,
                "stats": []
            }
        
        variant_stats = {}
        for label in stats:
            if label in variant_labels:
                variant_stats[label] = stats[label]
            # if label in constant_labels:
            else:
                entries[file_key][label] = stats[label]
        if variant_stats:
            entries[file_key]["stats"].append(variant_stats)

    for line in lines:
        line = line.strip()
        if line.startswith("#Times"):
            # Parse #Times data
            times = list(map(float, line.split("\t")[1:]))
            for i in range(0, len(times)-1):
                times[i+1] += times[i]
            edge_portions = None
        elif line.startswith("#Mems"):
            # Parse #Mems data
            mems = list(map(float, line.split("\t")[1:]))
        elif line.startswith("#CEdgePortions"):
            edge_portions = list(map(float, line.split("\t")[1:]))
        elif line.startswith('#CNode') or line.startswith('#CEdge'):
            continue
        elif line.startswith("#"):
            # Parse stats data
            key, value = line[1:].split()
            stats[key.strip()] = float(value) if '.' in value else int(value)

    file_key = f"{algo}-{bench}-{suffix}"
    if times:
        # print(edge_portions)
        if edge_portions is None:
            edge_portions = [0] * len(times)
        for i, t in enumerate(times):
            stat_i = {KEY_TIME: t, KEY_MEM: mems[i], KEY_CEDGE_PORTIONS: edge_portions[i]}
            store_stats(f'{file_key}-{i}', stat_i)
    else:# Save parsed entry
        store_stats(file_key, stats)

def parse_files_and_generate_json(file_names, output_dir):
    # Create output directory
    max_cv = 0
    min_cv = 100
    max_values = None
    max_id = None
    min_values = None
    min_id = None
    
    os.makedirs(output_dir, exist_ok=True)

    entries = {}
    for file_name in file_names:
        if debug_flag: print(file_name)
        # Read file content
        with open(file_name, 'r') as file:
            content = file.read()
        
        units = content.split(">>")[1:]  # 从第一个" >> "后开始拆分
        # 处理每个unit
        units = [remove_meta_info(f">> {unit.strip()}") for unit in units]

        for unit in units:
            process_unit(unit, entries)

    # Generate JSON files
    json_files = set()
    for file_key, data in entries.items():
        output_file = os.path.join(output_dir, f"{file_key}.json")
        if len(data[KEY_STATS]) == 0: continue
        
        # print(data[KEY_STATS])
        times = [entry[KEY_TIME] for entry in data[KEY_STATS]]
        mems = [entry[KEY_MEM] for entry in data[KEY_STATS]]
        average_time = sum(times) / len(times)
        average_mem = sum(mems) / len(mems)
        data[KEY_AVG_TIME] = average_time
        data[KEY_AVG_MEM] = average_mem
        data[KEY_StdDev_TIME] = standard_deviation(times, average_time)
        data[KEY_StdDev_MEM] = standard_deviation(mems, average_mem)
        data[KEY_CV_TIME] = data[KEY_StdDev_TIME] * 100 / average_time
        data[KEY_CV_MEM] = data[KEY_StdDev_MEM] * 100 / average_mem
        
        if data[KEY_CV_TIME] > max_cv:
            max_cv = data[KEY_CV_TIME]
            max_values = times
            max_id = output_file
        if data[KEY_CV_TIME] < min_cv:
            min_cv = data[KEY_CV_TIME]
            min_values = times
            min_id = output_file
        
        with open(output_file, 'w') as f:
            json.dump(data, f, indent=2)
        json_files.add(output_file)
        # print(f"Generated: {output_file}")
    print(f'"Max CV(%): {max_cv}: {max_values}, {max_id}"')
    print(f'"Min CV(%): {min_cv}: {min_values}, {min_id}"')
    print(f'"CV: {min_cv}-{max_cv}"')

    


# Output directory
output_dir = "output_jsons"

def get_interesting_files(DIR, ID):
    if not os.path.exists(DIR):
        return []
    file_names = os.listdir(DIR)
    interesting_fnames = [f'{DIR}/{file_name}' for file_name in file_names if file_name.startswith(ID)]
    return interesting_fnames

STAT_DIR = args.dir

if __name__ == '__main__':
    interesting_fnames = get_interesting_files(STAT_DIR, ARG_ID)
    interesting_fnames.extend(get_interesting_files(f'{STAT_DIR}/1b', ARG_ID))
    interesting_fnames.extend(get_interesting_files(f'{STAT_DIR}/sim', ARG_ID))
    # interesting_fnames = ['stats/1225-7-aa-ipocr-s01b.txt']
    parse_files_and_generate_json(interesting_fnames, output_dir)
