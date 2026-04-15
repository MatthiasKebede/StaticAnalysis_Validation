from prettytable import PrettyTable
import os
import sys
import math

import argparse

parser = argparse.ArgumentParser(description="A simple argument parsing example.")

parser.add_argument('-id', '--id', type=str, help='report id', required=False)
parser.add_argument('-dir', '--dir', type=str, help='stat dir', required=False, default='stats')
parser.add_argument('-debug', '--debug', type=bool, help='debug')

parser.add_argument('-fm', '--fm', type=str, help='output format', default='table')
parser.add_argument('-ss', '--ss', type=bool, help='sim stat', default=False)
parser.add_argument('-se', '--se', type=bool, help='sum edge', default=False)
# parser.add_argument('-latex', '--latex', type=bool, help='latex', default=False)
parser.add_argument('-ne', '--ne', type=bool, help='node and edge', default=False)
parser.add_argument('-algo', '--algo', nargs='+', type=str, help='A list of algorithms')
parser.add_argument('-spu', '--spu', nargs='+', type=int, help='two column index for speedups')
parser.add_argument('-red', '--red', nargs='+', type=int, help='two column index for reduction')
parser.add_argument('-bench', '--bench', nargs='+', type=str, help='included benchmarks')
parser.add_argument('-avg', '--avg', type=int, help='compute average?')
parser.add_argument('-mean', '--mean', type=str, help='geo or ari means', default=None)

KEY_MEM = '#Mem'
KEY_TIME = '#Time'
KEY_ID = '#ID'
KEY_SRC = '#Srcs'
KEY_SNK = '#snks'
KEY_SUMEDGE = '#SumEdges'
KEY_CHECK = '#Checks'
KEY_AVG = '\\avg'

args = parser.parse_args()
ARG_ID = args.id
ARG_STAT_DIR = args.dir
ARG_ALGO = args.algo
ARG_SPU = args.spu
ARG_RED = args.red
ARG_SS = args.ss
ARG_SE = args.se
ARG_NE = args.ne
# ARG_LATEX = args.latex
ARG_FORMAT = args.fm
ARG_AVG = args.avg
debug_flag = args.debug
included_bench = args.bench


im_the_boss = (__name__ == "__main__")

def remove_invalid_nums(numbers): 
	nums = []
	for num in numbers:
		if num != '-':
			nums.append(num)
	return nums

# 定义计算几何平均数的函数
def geometric_mean(numbers):
    nums = remove_invalid_nums(numbers)
    if not nums or any(x <= 0 for x in nums):
        return "All elements must be positive numbers for geometric mean calculation."
    
    product = math.prod(nums)

    n = len(nums)
    geometric_mean = product ** (1 / n)
    return geometric_mean



def arithmetic_mean(numbers):
	nums = remove_invalid_nums(numbers)

	return sum(nums) / len(nums) if len(nums) > 0 else float('nan')

# geomeans
average_mean = geometric_mean if args.mean is None else arithmetic_mean


def round2(num):
	return round(num, 2)

def replace_txts(line: str):
    return line.replace('VmrssInMB', KEY_MEM).replace('AnalysisTime', KEY_TIME)

KEYS_ID_ONLY = [KEY_ID]
KEYS_COMMON = [KEY_ID, '#Nodes', '#Edges', KEY_SRC, KEY_SNK]
KEYS_performance = [KEY_TIME, KEY_MEM]
KEYS_performance = [KEY_TIME, ]
KEYS_reduction = ['#NodeRed', '#EdgeRed']
KEYS_sumedges = [KEY_SUMEDGE, KEY_CHECK]

def print_by_table_format(keys, rows):
	table = PrettyTable()
	table.field_names = keys
	for row in rows:
		table.add_row(row)
	# print(table)
	return table

def print_by_bar_format(keys, rows):
	for j in range(len(rows[0])):
		for i in range(len(rows)):
			print(f'({i+1}, {rows[i][j]})', end=' ')
		print()

# ``>> skewed benchfiles/pegs/lbm.g`` ==> lbm.g
def get_bench_id(line: str):
	filename = line.split('/')[-1].strip('\n')
	# ==> lbm
	new_filename, extension = os.path.splitext(filename)
	return new_filename

# 818-aa.pcfg-tailorf.txt ==> tailorf
def get_report_id(fname: str):
    return fname[:-4].split('-')[-1].strip('\n')

def parse_raw_str(v: str):
	try:
		num = int(v)
		v = "{:,}".format(num)
	except ValueError:
		pass

	try:
		if '.' in v: 
			num = round(float(v), 2)
			# print(num)
			# v = "{:.2f}".format(num)
			# v = "{:,}".format(num)
			v = "{:,.2f}".format(num)
	except ValueError:
		pass
	return v

def raw_str_to_int(v: str):
	try:
		num = int(v)
		v = "{:,}".format(num)
	except ValueError:
		pass
	return v

def raw_str_to_float(v: str):
	try:
		num = round(float(v), 2)
		# print(num)
		# v = "{:.2f}".format(num)
		# v = "{:,}".format(num)
		v = "{:,.2f}".format(num)
	except ValueError:
		pass
	return v

def update_kv_map(kv_map: dict, k: str, v):
	# v = parse_raw_str(v)
	kv_map.update({k: v})

def generate_report(key_str: list, report_id: str, fname: str):
	def kv_map_to_row(kv_map):
		row = []
		for k in key_str:
			v = kv_map.get(k)
			if v is None: continue
			row.append(v)
		return row

	rows = []
	with open(fname, 'r') as f:
		lines = f.readlines()
		kv_map = None
		for line in lines:
			line = replace_txts(line)
			if line.startswith('>>'):
				if kv_map: 
					rows.append(kv_map_to_row(kv_map))
				kv_map = {}
				for key in key_str:
					if key is KEY_ID:
						update_kv_map(kv_map, KEY_ID, get_bench_id(line))
					else:
						update_kv_map(kv_map, key, '-')

			else:
				parts = line.strip('\n').split()
				if len(parts) == 0: continue
				if parts[0] in key_str:
					update_kv_map(kv_map, parts[0], parts[1])
		if kv_map:
			rows.append(kv_map_to_row(kv_map))

	if report_id: 
		key_str = [f'{report_id}:{k}' for k in key_str]
	return key_str, rows

def apply_func_to_two_columns(rows, col1: int, col2: int, func):
	data = []
	for row in rows:
		data.append(func(row[col1-1], row[col2-1]))
	return data

def str_to_num(val):
	val = val.replace(",", "")
	try:
		return int(val)
	except:
		return float(val)

def compute_spu(val1, val2):
	# val1, val2 = str_to_num(val1), str_to_num(val2)
	try:
		val1, val2 = str_to_num(val1), str_to_num(val2)
		return round2(val1 / val2)
	except:
		return '-'

def compute_avg(val1, val2):
	try:
		val1 = str_to_num(val1)
		return round2(val1)
	except:
		return '-'

def compute_red(val1, val2):
	try:
		val1, val2 = str_to_num(val1), str_to_num(val2)
		return round2(100 * (1 - val2 / val1))
	except:
		return '-'


def debug(x):
	if debug_flag: print(x)


AA_Bench = ['xz', 'nab', 'leela', 'x264', 'parest', 'povray', 
           'imagick', 'omnetpp', 'cactus', 'perlbench']
PA_Bench = ["lusearch", "tomcat", "tradebeans", "tradesoap", "avrora", 
           "xalan", "luindex","sunflow", "eclipse", "h2", "batik", "pmd", "fop"]
def sort_combined_rows(combined_rows):
    if combined_rows[0][0] in AA_Bench: Bench = AA_Bench
    elif combined_rows[0][0] in PA_Bench: Bench = PA_Bench
    return sorted(combined_rows, key=lambda row: Bench.index(row[0]) if row[0] in Bench else float('inf'))

# todo: original gen_avg_row = True
def main(id: str, keys_other: list, algos: list, gen_avg_row = ARG_AVG, ne_stat = ARG_NE):
	debug(f'{id, algos}')
	interesting_fnames = []
	for fname in os.listdir(ARG_STAT_DIR):
		if fname.startswith(id):
			report_id = get_report_id(fname)
			if algos is None or report_id in algos:
				# print(report_id)
				interesting_fnames.append(fname)
				# print(rows)

	if len(interesting_fnames) == 0:
		print('no reports selected, exiting...')
		exit()
	# order the file names
	if algos:
		order_dict = {key: i for i, key in enumerate(algos)}
		interesting_fnames = sorted(interesting_fnames, 
						key=lambda x: order_dict[get_report_id(x)])

	debug("file names and algos: " + str(interesting_fnames) + str(algos))
 

	key_str, rows = generate_report(KEYS_COMMON if ne_stat else KEYS_ID_ONLY, None, os.path.join(ARG_STAT_DIR, interesting_fnames[-1]))
	combined_keys = key_str.copy()
	rows_to_be_combined = [rows]

	for fname in interesting_fnames:
		report_id = get_report_id(fname)
		key_str, rows = generate_report(keys_other, report_id, os.path.join(ARG_STAT_DIR, fname))
		combined_keys.extend(key_str)
		rows_to_be_combined.append(rows)
		debug(key_str)
		debug(rows)
	
	debug(interesting_fnames)
	# debug(rows_to_be_combined)
	debug(rows)

	combined_rows = []
	for i in range(len(rows_to_be_combined[0])):
		row = []
		for rows in rows_to_be_combined:
			row.extend(rows[i])
		if included_bench is None or not set(included_bench).isdisjoint(row):
			combined_rows.append(row)

	# print(combined_keys)
	combined_rows = sort_combined_rows(combined_rows)
	debug(combined_keys)
	debug(combined_rows)

	column_cnt = len(combined_rows[0])
	row_cnt = len(combined_rows)
	row_types = [int for i in range(column_cnt)]
	avg_row = [KEY_AVG]
	for j in range(1, column_cnt):
		sum, cnt = 0.0, 0
		for i in range(row_cnt):
			v = combined_rows[i][j]
			if v == '-': continue
			if '.' in v: row_types[j] = float
			sum += str_to_num(v)
			cnt += 1
		avg = round2(sum / cnt) if row_types[j] is float else int(round(sum / cnt, 0))
		avg_row.append(str(avg))

	if gen_avg_row:
		combined_rows.append(avg_row)
		print(avg_row)
		exit(0)
		row_cnt += 1

	# format
	for i in range(row_cnt):
		for j in range(1, column_cnt):
			v = combined_rows[i][j]
			if v == '-': continue
			if row_types[j] is float:
				combined_rows[i][j] = raw_str_to_float(v)
			elif row_types[j] is int:
				combined_rows[i][j] = raw_str_to_int(v)
			else:
				print('format error!!')

	if not im_the_boss:
		return combined_keys, combined_rows

	if ARG_FORMAT == 'latex':
		for row in combined_rows:
			id = row[0]
			if id != KEY_AVG:
				id = "\\bench{" + id.strip('.g') + "}"
			print(f'{id}', end='')
			i = 1
			while i < len(row):
				print(f'\t& {row[i]}', end='')
				i += 1
			print(' \\\\')
	elif ARG_FORMAT == 'table': 
		print_by_table_format(combined_keys, combined_rows)
	elif ARG_FORMAT == 'bar':
		print_by_bar_format(combined_keys, combined_rows)
	if ARG_SPU:
		data = apply_func_to_two_columns(combined_rows, ARG_SPU[0], ARG_SPU[1], compute_spu)
		print(data, round2(average_mean(data)))
 
	if ARG_RED:
		data = apply_func_to_two_columns(combined_rows, ARG_RED[0], ARG_RED[1], compute_red)
		print(data, round2(average_mean(data)))
	
	if ARG_AVG:
		data = apply_func_to_two_columns(combined_rows, ARG_AVG, ARG_AVG, compute_avg)


if im_the_boss:
	if ARG_SE:
		main(ARG_ID, KEYS_sumedges, ARG_ALGO)
	elif ARG_SS:
		main(ARG_ID, KEYS_reduction, ARG_ALGO)
	else:
		main(ARG_ID, KEYS_performance, ARG_ALGO)