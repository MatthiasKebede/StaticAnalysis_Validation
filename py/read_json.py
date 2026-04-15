import json
from pathlib import Path
from prettytable import PrettyTable
import os
import pandas as pd

from common import *


latex_separator = ' & '
latex_newline = ' \\\\\n'
tab_separator = ' & '
tab_newline = '\n'

print_latex = False
bc_mode = False

def format_num_in_rows(rows):
    formatted_rows = []
    for row in rows:
        formatted_row = []
        for item in row:
            if isinstance(item, (int, float)):  # 判断是否为数字类型
                formatted_row.append(f"{item:,.2f}" if isinstance(item, float) else f"{item:,}")
            else:
                formatted_row.append(str(item))  # 非数字类型直接转换为字符串
        formatted_rows.append(formatted_row)
    return formatted_rows

def print_table(rows, field_names):
    table = PrettyTable()
    table.field_names = field_names
    table.add_rows(rows)
    print(table)

def print_table_x(first_col, first_field, rows, field_names):
    field_names = [first_field] + field_names
    rows = [[first_col[i]] + row for i, row in enumerate(rows)]
    print_table(rows, field_names)

def bench_txt(bench):
    return '\\bench{'+bench+'}'

def table23(benchmarks, algorithms, suffix, directory, separator="\t"):
    isDacapo = (benchmarks == PA_Bench)
    rows = []
    avg_data = {KEY_NODES: [], KEY_EDGES: [], KEY_SRCS: [], KEY_SNKS: []}  # 用来存储每列的数值
    if isDacapo:
        avg_data[KEY_CLASSES] = []
        avg_data[KEY_REACH_APP_METHODS] = []
    for algo in algorithms:
        avg_data[f"{algo}:{KEY_TIME}"] = []
        avg_data[f"{algo}:{KEY_MEM}"] = []
    
    for bench in benchmarks:
        row = [bench_txt(bench)]
        dacapo_bench_info = Path(directory) / 'info' / f"{bench}-info.json"
        if dacapo_bench_info.exists():
            with open(dacapo_bench_info, "r") as f:
                data = json.load(f)
                classes = data[KEY_CLASSES]
                reach_mtds = data[KEY_REACH_APP_METHODS]
                row.extend([classes, reach_mtds])
                avg_data[KEY_CLASSES].append(classes)
                avg_data[KEY_REACH_APP_METHODS].append(reach_mtds)
        # 从最后一个算法的 JSON 文件中提取附加信息
        last_algo_file = Path(directory) / f"{algorithms[-1]}-{bench}-{suffix}.json"
        if last_algo_file.exists():
            with open(last_algo_file, "r") as f:
                data = json.load(f)
                nodes = data[KEY_NODES]
                edges = data[KEY_EDGES]
                srcs = data[KEY_SRCS]
                snks = data[KEY_SNKS]
                
                avg_data[KEY_NODES].append(nodes)
                avg_data[KEY_EDGES].append(edges)
                avg_data[KEY_SRCS].append(srcs)
                avg_data[KEY_SNKS].append(snks)
        else:
            nodes = edges = srcs = snks = "-"
        row.extend([nodes, edges, srcs, snks])

        # 为每个算法提取 Time 和 Mem
        for algo in algorithms:
            time = read_metric(algo, bench, suffix, KEY_TIME)
            mem = read_metric(algo, bench, suffix, KEY_MEM)
            if time is not None and mem is not None:
                row.extend([time, mem])
                avg_data[f"{algo}:{KEY_TIME}"].append(time)
                avg_data[f"{algo}:{KEY_MEM}"].append(mem)
            else:
                row.extend(["-", "-"])
        
        # 添加到结果表格
        rows.append(row)
    
    # 计算平均值并添加到最后一行
    avg_row = ["Geo."]
    if isDacapo:
        avg_row.extend([
            round(geometric_mean(avg_data[KEY_CLASSES])),
            round(geometric_mean(avg_data[KEY_REACH_APP_METHODS]))
        ])
    allnodes, alledges, allsrcs, allsnks = avg_data[KEY_NODES], avg_data[KEY_EDGES], avg_data[KEY_SRCS], avg_data[KEY_SNKS]
    avg_row.extend([
        round(geometric_mean(allnodes)),
        round(geometric_mean(alledges)),
        round(geometric_mean(allsrcs)),
        round(geometric_mean(allsnks)),
    ])
    
    # 计算每个算法的平均值
    for algo in algorithms:
        times = avg_data[f"{algo}:{KEY_TIME}"]
        mems = avg_data[f"{algo}:{KEY_MEM}"] 
        time_avg = geometric_mean(times, 2) if times else "-"
        mem_avg = geometric_mean(mems, 2) if mems else "-"
        avg_row.extend([time_avg, mem_avg])
    
    rows.append(avg_row)
    rows = format_num_in_rows(rows)

    if print_latex:
        for row in rows:
            print(separator.join(row), end=(latex_newline if separator is latex_separator else tab_newline))
        print('')
    else:
        if isDacapo:
            field_names = ["Bench.", "Cls", "RM", "Nodes", "Edges", "Srcs", "Snks"]
        else:
            field_names = ["Bench.", "Nodes", "Edges", "Srcs", "Snks"]
        for algo in algorithms:
            field_names.extend([f"{algo}:Time", f"{algo}:Mem"])
        print_table(rows, field_names)


# AA_Bench = ['xz', 'nab', 'leela', 'x264', 'parest', 'povray', 
#            'imagick', 'omnetpp', 'cactus', 'perlbench']
# PA_Bench = ["lusearch", "tomcat", "tradebeans", "tradesoap", "avrora", 
#            "xalan", "luindex","sunflow", "eclipse", "h2", "batik", "pmd", "fop"]

AA_Bench = ['nab', 'xz', 'cactus', 'leela', 'x264', 'povray', 'parest', 
           'imagick', 'omnetpp',  'perlbench']
PA_Bench = ["avrora", "batik", "eclipse", "fop", "h2", 
            "luindex", "lusearch", "pmd", "sunflow", "tomcat", 
            "tradebeans", "tradesoap", "xalan"]


Algos_Perf = ['pocr', 'fold', 'dfa', 'com']

suffix = "g"


def read_metric(algorithm, bench, suffix, key):
    val = None
    file_name = f"{algorithm}-{bench}-{suffix}.json"
    file_path = Path(directory) / file_name
    if key == KEY_TIME: key = KEY_AVG_TIME
    if key == KEY_MEM: key = KEY_AVG_MEM

    if file_path.exists():
        with open(file_path, "r") as f:
            data = json.load(f)
            if key in [KEY_TIME, KEY_MEM]:
                val = data.get(KEY_STATS, [{}])[0].get(key, None)
            else:
                val = data.get(key, None)
    return val

def speedup_ratios(benchmarks, algo_suffix_pairs, detail=False):
    # 保存每个版本的加速比（不包括首个版本）
    all_speedup_ratios = {pair[0]: [] for pair in algo_suffix_pairs[1:]}  
    benchmark_speedups = {}  # 保存每个基准的加速比
    valid_bench = []
    for bench in benchmarks:
        times = []
    
        # 对其他组合（如 pocr-s0 和 pocr-s1）计算时间和
        for pair in algo_suffix_pairs:
            total_time = 0
            for algorithm, suffix in pair:
                time = read_metric(algorithm, bench, suffix, KEY_TIME)
                if time is not None:
                    total_time += time
                else:
                    total_time = 0
                    break
            
            # 计算组合的总时间
            if total_time > 0:
                times.append(total_time)
            else:
                times.append(None)
        if not times[0]: continue
        valid_bench.append(bench)
        # 计算加速比
        speedup_ratios = []
        for time in times[1:]:
            if time is not None and time > 0:
                # 对 pocr-s0, pocr-s1 等加速比计算相对于 pocr-g 和 pocr-f 的加速比
                speedup_ratios.append(times[0] / time)  # 计算加速比
            else:
                speedup_ratios.append(None)

        benchmark_speedups[bench] = speedup_ratios

        # 更新到总加速比字典中
        for i, speedup in enumerate(speedup_ratios):
            if speedup is not None:
                suffix = algo_suffix_pairs[i + 1][0]  # 获取当前的suffix
                all_speedup_ratios[suffix].append(speedup)

    # 计算几何平均加速比
    geometric_means = {}
    for suffix, speedups in all_speedup_ratios.items():
        if speedups:
            geometric_means[suffix] = round(geometric_mean(speedups), 2)
        else:
            geometric_means[suffix] = "No valid speedups"
    
    if print_latex:
        if detail:
            for bench in valid_bench:
                print(bench_txt(bench), end=', ')
                
            print("\nBenchmark Speedups:")
            for bench, speedups in benchmark_speedups.items():
                print(f"{bench} ", end='')
                for spu in speedups:
                    print(f'& {spu}', end='')
                print()
    elif detail:
        print_table_x(valid_bench, 'Bench.', format_num_in_rows(benchmark_speedups.values()), ['GF', 'Moye', 'Com'])

        # print(f'{len(benchmark_speedups)} benchmarks')
    geo_means = []
    for version, geo_mean in geometric_means.items():
        geo_means.append(geo_mean)
    return geo_means

def base_computer(benchmarks, algo_suffix_pairs, key, func, detail, round_bit = 2):
    # 保存每个版本的内存缩减比（不包括首个版本）
    all_reduction_ratios = {pair: [] for pair in algo_suffix_pairs[1:]}  
    valid_bench = []
    for bench in benchmarks:
        mems = []
        for algorithm, suffix in algo_suffix_pairs:
            mem = read_metric(algorithm, bench, suffix, key)
            mems.append(mem)
        
        if not mems[0]: continue
        else: valid_bench.append(bench)

        # 计算内存缩减比
        reduction_ratios = []
        for mem in mems[1:]:
            if mem is not None and mem > 0:
                reduction_ratios.append(func(mems[0], mem))  
            else:
                reduction_ratios.append(None)

        for i, reduction in enumerate(reduction_ratios):
            if reduction is not None:
                suffix = algo_suffix_pairs[i + 1]  
                all_reduction_ratios[suffix].append(reduction)

    geometric_means = {}
    for suffix, reductions in all_reduction_ratios.items():
        if reductions:
            geometric_means[suffix] = geometric_mean(reductions, round_bit)
        else:
            geometric_means[suffix] = "No valid reductions"
    
    if print_latex:
        if detail:
            print("Detailed Data:")
            for bench in valid_bench:
                print(bench_txt(bench), end=', ')
            print()
            for suffix, reductions in all_reduction_ratios.items():
                print(f"{suffix}: ", end='')
                for i, red in enumerate(reductions):
                    print((i+1, red), end=' ')
                print('')
    else:
        if detail:
            print_table_x(['GF', 'Moye', 'Com'], 'Algo.', format_num_in_rows(all_reduction_ratios.values()), valid_bench)

        # print("Geometric Means:")
    flat_data = []
    for version, geo_mean in geometric_means.items():
        # if detail: print(f"{version}: {geo_mean}")
        flat_data.append(geo_mean)
    # return {"all_reductions": all_reduction_ratios, "geometric_means": geometric_means, "flat_data": flat_data}
    return flat_data

def reduction_rate(benchmarks, algo_suffix_pairs, key, detail=False):
    return base_computer(benchmarks, algo_suffix_pairs, key, lambda x, y: (x - y)*100/x, detail)

def portion(benchmarks, algo_suffix_pairs, key):
    return base_computer(benchmarks, algo_suffix_pairs, key, lambda x, y: (y / x)*100, True, 3)

def check_times(benchmarks, algo_suffix_pairs):
    return base_computer(benchmarks, algo_suffix_pairs, KEY_CHECKS, lambda x, y: (x / y), True)

def node_edge_reduction(benchmarks, algorithms, suffix):
    all_nodereds = []
    all_edgereds = []
    avg_reds = []
    for algo in algorithms:
        nodereds = []
        edgereds = []
        for bench in benchmarks:
            nodereds.append(read_metric(algo, bench, suffix, KEY_NODERed))
            edgereds.append(read_metric(algo, bench, suffix, KEY_EDGERed))
        all_nodereds.append(nodereds)
        all_edgereds.append(edgereds)
        avg_reds.append((round(geometric_mean(nodereds), 2), round(geometric_mean(edgereds), 2)))
    if print_latex:
        for bench in benchmarks:
            print(bench_txt(bench), end=', ')
        print()
        print('node reductions')
        for nodereds in all_nodereds:
            for i, red in enumerate(nodereds):
                print((i+1, red), end=' ')
            print()
        print('edge reductions')
        for edgereds in all_edgereds:
            for i, red in enumerate(edgereds):
                print((i+1, red), end=' ')
            print()
        for p in avg_reds:
            print(p)
    else:
        print_table_x(['GF', 'Moye', 'Com'], 'Algo.', format_num_in_rows(all_nodereds), benchmarks)
        print_table_x(['GF', 'Moye', 'Com'], 'Algo.', format_num_in_rows(all_edgereds), benchmarks)

def scale_table(algo_bench_list):
    rows = []
    for bench in Java_Scale_Bench + CPP_Scale_Bench:
        # Print the header for each benchmark
        language = 'Java' if bench in Java_Scale_Bench else 'C/C++'
        row = [bench_txt(bench), language]

        # Iterate through each algorithm and suffix pair
        for algo, suffix in algo_bench_list:
            time_val = read_metric(algo, bench, suffix, KEY_TIME)
            mem_val = read_metric(algo, bench, suffix, KEY_MEM)
            
            # Add the time and memory values for each algorithm-suffix pair
            row.append(format_number(time_val) if time_val is not None else '-')
            row.append(format_number(mem_val) if mem_val is not None else '-')
        rows.append(row)

    if print_latex:
        for row in rows:
            # Print the row with & separator
            print(" & ".join(row) + " \\\\")
    else:
        # Print the table with tab separator
        print_table(rows, ["Bench.", "Lang.", "GF Time", "GF Mem", "Moye Time", "Moye Mem", "Com Time", "Com Mem"])

directory = "output_jsons"

import sys

def print_portion(cmd_name, num):
    print("\\newcommand{\\"+ cmd_name + "}{\\newtxt{" + str(num) + "\\%}\\xspace}")
def print_spu(cmd_name, num):
    print("\\newcommand{\\"+ cmd_name + "}{\\newtxt{\\(" + str(num) + "\\times\\)}\\xspace}")

if len(sys.argv) < 2:
    print('no cmd~')
    exit(0)

def aq_spu():
    algo_suffix_pairs = [
        [('pocr', 'g')],  
        [('pocr', 'f')] , 
        [('pocr', 's0')] , 
        [('pocr', 'c')] , 
        ]
    print('\n==== Points-to Analysis Speedups')
    pa_results = speedup_ratios(PA_Bench, algo_suffix_pairs, True)
    print('\n==== Alias Analysis Speedups')
    aa_results = speedup_ratios(AA_Bench, algo_suffix_pairs, True)

    results = pa_results + aa_results

    if print_latex:
        cmd_ids = ['ptspugf', 'ptspu', 'ptspucomb', 'aaspugf', 'aaspu', 'aaspucomb']    
        for i in range(len(cmd_ids)):
            print_spu(cmd_ids[i], results[i])
    else:
        cmd_ids = ['Points-to, GF', 'Points-to, Moye', 'Points-to, Com',
                   'Alias, GF', 'Alias, Moye', 'Alias, Com']
        for i in range(len(cmd_ids)):
            print(cmd_ids[i], results[i])
#
def aq_spu_x(id):
    algo_suffix_pairs = [
        [('pocr', 'g')],  
        [('pocr', 'f')] , 
        [('pocr', 's0')] , 
        [('pocr', 'c')] , 
        ]
    pat = speedup_ratios(PA_Bench, algo_suffix_pairs)
    aat = speedup_ratios(AA_Bench, algo_suffix_pairs)
    print(f'pat_{id} = ', pat)
    print(f'aat_{id} = ', aat)
    
    flat_pairs = [p[0] for p in algo_suffix_pairs]
    pam = reduction_rate(PA_Bench, flat_pairs, KEY_MEM)
    aam = reduction_rate(AA_Bench, flat_pairs, KEY_MEM)
    
    print(f'pam_{id} = ', pam)
    print(f'aam_{id} = ', aam)

#
def bc_spu(pc):
    def batch_aq(Bench, baseline_suffix, batch_suffix):
        baseline_pair = [('pocr', 'g')] if baseline_suffix == 'g' else [('pocr', 'f'), ('fold', 'g')]
        pairs = [baseline_pair]
        if batch_suffix not in ['s0', 'c']: 
            print('error')
            exit(0)
        preanalysis = 'dfa' if batch_suffix == 's0' else 'com'
        batches = [
            [
                ('ipocr', f'{batch_suffix}{pc}b-batch-{i}'), # main analysis
                (preanalysis, f'{pc}b{i}') # pre-analysis
             ] 
            for i in range(10)]
        pairs.extend(batches)
        return speedup_ratios(Bench, pairs)

    def batch_aq_line_chart(Bench):
        moyeCfl = batch_aq(Bench, 'g', 's0')
        moyeGf = batch_aq(Bench, 'f', 's0')
        combCfl = batch_aq(Bench, 'g', 'c')
        combGf = batch_aq(Bench, 'f', 'c')
        results = [
            moyeCfl, moyeGf, combCfl, combGf
            ]
        if print_latex:
            for col in range(len(results[0])):
                print(f'{col+1}', end='')
                for row in range(len(results)):
                    print(f' & {results[row][col]}', end='')
                print('')
        else:
            print_table_x(['Moye for CFL', 'Moye over GF', 'Comb for CFL', 'Comb over GF'], 'ID.', 
                          format_num_in_rows(results), ['1', '2', '3', '4', '5', '6', '7', '8', '9', '10'])
        
        ret = [] # key batches
        for res in results:
            ret.extend([res[0], res[(len(res)-1)//2], res[-1]])
        return ret
    
    print('\n==== Points-to Analysis Speedups in batch setting')
    pa_ret = batch_aq_line_chart(PA_Bench)
    print('\n==== Alias Analysis Speedups in batch setting')
    aa_ret = batch_aq_line_chart(AA_Bench)

    def print_batch_latex_cmd(data, analysis):
        i = 0
        for algo in ['Moye', 'Comb']: 
            for baseline in ['Cfl', 'Gf']:
                for suffix in ['One', 'Five', 'Ten']:
                    print('\\newcommand{\\' f'{analysis}Spu' 
                        + f'{algo}{baseline}{suffix}' 
                        + '}{\\newtxt{\\('
                        + str(data[i])
                        +'\\times\\)}\\xspace}')
                    i += 1
    if print_latex:
        print_batch_latex_cmd(pa_ret, 'pa')
        print()
        print_batch_latex_cmd(aa_ret, 'aa')
#
def preanalysis_portion():
    pa_time = portion(PA_Bench, [('pocr', 'g'),  ('fold', 'g'), ('dfa', 'g')], KEY_TIME)
    pa_mem = portion(PA_Bench, [('pocr', 'g'),  ('fold', 'g'), ('dfa', 'g')], KEY_MEM)   
    
    aa_time = portion(AA_Bench, [('pocr', 'g'),  ('fold', 'g'), ('dfa', 'g')], KEY_TIME)
    aa_mem = portion(AA_Bench, [('pocr', 'g'),  ('fold', 'g'), ('dfa', 'g')], KEY_MEM)
    print_portion('ptgftime', pa_time[0])
    print_portion('pttooltime', pa_time[1])
    print_portion('ptgfmem', pa_mem[0])
    print_portion('pttoolmem', pa_mem[1])
    print_portion('aagftime', aa_time[0])
    print_portion('aatooltime', aa_time[1])
    print_portion('aagfmem', aa_mem[0])
    print_portion('aatoolmem', aa_mem[1])
#
def mem_red():
    print('\n==== Points-to Analysis Memory Reduction')
    pa_red = reduction_rate(PA_Bench, [('pocr', 'g'),  ('pocr', 'f'), ('pocr', 's0'), ('pocr', 'c')], KEY_MEM, True)
    print('\n==== Alias Analysis Memory Reduction')
    aa_red = reduction_rate(AA_Bench, [('pocr', 'g'),  ('pocr', 'f'), ('pocr', 's0'), ('pocr', 'c')], KEY_MEM, True)

    red = pa_red + aa_red
    
    if print_latex:
        cmd_ids = ['ptmemredgf', 'ptmemred', 'ptmemredcomb', 'aamemredgf', 'aamemred', 'aamemredcomb']
        for i in range(len(cmd_ids)):
            print_portion(cmd_ids[i], red[i])
    else:
        cmd_ids = ['Points-to, GF', 'Points-to, Moye', 'Points-to, Com',
                   'Alias, GF', 'Alias, Moye', 'Alias, Com']
        for i in range(len(cmd_ids)):
            print(cmd_ids[i], red[i])

#
def sum_red():
    print('\n==== Points-to Analysis Summary-Edge Reduction')
    pa_red = reduction_rate(PA_Bench, [('pocr', 'g'),  ('pocr', 'f'), ('pocr', 's0'), ('pocr', 'c')], KEY_SUM, True)
    print('\n==== Alias Analysis Summary-Edge Reduction')
    aa_red = reduction_rate(AA_Bench, [('pocr', 'g'),  ('pocr', 'f'), ('pocr', 's0'), ('pocr', 'c')], KEY_SUM, True)
    reds = pa_red + aa_red
    if print_latex:
        cmd_ids = ['ptsumredgf', 'ptsumred', 'ptsumredcomb', 'aasumredgf', 'aasumred', 'aasumredcomb']
        for i in range(len(cmd_ids)):
            print_portion(cmd_ids[i], reds[i])
    else:
        cmd_ids = ['Points-to, GF', 'Points-to, Moye', 'Points-to, Com',
                   'Alias, GF', 'Alias, Moye', 'Alias, Com']
        for i in range(len(cmd_ids)):
            print(cmd_ids[i], reds[i])
    

#
def bc_edge_portion(pc):
    PA_GF_Bench = ["avrora", "eclipse", "h2", "luindex", "lusearch", "sunflow", "tomcat", "tradebeans", "tradesoap", "xalan"]
    AA_GF_Bench = ['nab', 'xz', 'leela', 'x264', 'povray', 'parest',]

    def edge_portion(BENCH):
        def get_edge_portion(algo, suffix, key):
            if key == KEY_CEDGE_PORTIONS:
                return [read_metric(algo, bench, suffix, key) for bench in BENCH]
            else:
                return [(100 - read_metric(algo, bench, suffix, key)) for bench in BENCH]

        data_id = [
                    ['ipocr', f's0{pc}b-batch-0', KEY_CEDGE_PORTIONS], 
                    ['ipocr', f's0{pc}b-batch-4', KEY_CEDGE_PORTIONS], 
                    ['ipocr', f's0{pc}b-batch-9', KEY_CEDGE_PORTIONS], 
                    ['dfa', 'g', KEY_EDGERed],
                    ['ipocr', f'c{pc}b-batch-0', KEY_CEDGE_PORTIONS], 
                    ['ipocr', f'c{pc}b-batch-4', KEY_CEDGE_PORTIONS],  
                    ['ipocr', f'c{pc}b-batch-9', KEY_CEDGE_PORTIONS],  
                    ['com', 'g', KEY_EDGERed]]
        data = []
        for id in data_id:
            data.append(get_edge_portion(id[0], id[1], id[2]))

        # print(data)
        
        row_ids = ['M_1', 'M_5', 'M_{10}', 'M_{max}', 'C_1', 'C_5', 'C_{10}', 'C_{max}']
        row_ids = [f'\\({id}\\)' for id in row_ids]
        col_ids = [bench_txt(bench) for bench in BENCH]
        df = pd.DataFrame(data, index=row_ids, columns=col_ids)

        if print_latex:
            num_columns = len(df.columns)
            column_format = '|c|' + 'r|' * 10 + '|r|' + 'r|' * (num_columns - 11)

            # 生成 LaTeX 表格，不包括 Pandas 默认标题行
            latex_table = df.to_latex(
                index=True,
                header=False,  # 不包括默认的标题
                float_format="%.2f",
                column_format=column_format
            )

            # 修改表头部分，让列标题居中
            latex_table = latex_table.replace(
                "\\toprule",
                "\\toprule\n\\multicolumn{1}{|c|}{Row ID} & " +
                " & ".join([f"\\multicolumn{{1}}{{c|}}{{{col}}}" for col in df.columns]) + " \\\\ \\hline"
            )

            # 输出最终的 LaTeX 表格
            print(latex_table)
        else:
            print(df.round(2))

    edge_portion(PA_GF_Bench)
    edge_portion(AA_GF_Bench)
#
cmd = sys.argv[1]

mode = sys.argv[-1]
if mode not in ['latex', 'tab']:
    print('error mode')
    exit(0)
print_latex = (mode == 'latex')

if cmd == 'tab23':
    # table 2, 3
    table23(PA_Bench, Algos_Perf, suffix, directory, separator=latex_separator)
    table23(AA_Bench, Algos_Perf, suffix, directory, separator=latex_separator)
elif cmd == 'scale':
    CPP_Scale_Bench = ['cactus','povray', 'imagick', 'omnetpp', 'perlbench']
    Java_Scale_Bench = ["batik", "eclipse", "fop", "h2", "pmd"]
    algo_suffix_pairs = [
        ('pocr', 'f') , 
        ('pocr', 's0') , 
        ('pocr', 'c')] 
    scale_table(algo_suffix_pairs)
elif cmd == 'aq_spu':
    aq_spu()
elif cmd == 'bc_spu':
    pc = int(sys.argv[2])
    bc_spu(pc)
elif cmd == 'bc_edge':
    pc = int(sys.argv[2])
    bc_edge_portion(pc)
elif cmd == 'fcast':
    os.system('rm output_jsons/*.json')
    os.system('python genjson.py fail-cast')
    node_edge_reduction(PA_Bench, ['dfa'], 'g')
elif cmd == 'ne_red':
    node_edge_reduction(PA_Bench, ['fold', 'dfa', 'com'], 'g')
    node_edge_reduction(AA_Bench, ['fold', 'dfa', 'com'], 'g')
elif cmd == 'mem_red':
    mem_red()
elif cmd == 'sum_red':
    sum_red()
elif cmd == 'portion':
    preanalysis_portion()
elif cmd == 'checks':
    pa_data = check_times(PA_Bench, [('pocr', 'f'), ('pocr', 's0')])
elif cmd == 'aq_spu_x':
    aq_spu_x(sys.argv[2])