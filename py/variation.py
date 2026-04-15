import math

# Standard deviation calculation function
def standard_deviation(values, mean):
    return math.sqrt(sum((x - mean) ** 2 for x in values) / len(values))

def calculate_avg_and_std(data):
    # Calculate the averages (mean) for each column
    averages = [sum(values) / len(values) for values in zip(*data)]
    
    # Calculate standard deviations for each column
    std_devs = [standard_deviation(column, mean) for column, mean in zip(zip(*data), averages)]
    
    # Calculate Coefficient of Variation (CV) for each column
    cvs = [(std_dev / avg) * 100 if avg != 0 else 0 for std_dev, avg in zip(std_devs, averages)]
    
    # print("Averages:", averages)
    # print("Standard Deviations:", std_devs)
    # print("Coefficients of Variation:", cvs)
    
    return averages, std_devs, cvs


# Example data
# data_pa = [
#     (4.45, 6.87, 32.4),
#     (4.35, 6.98, 31.53),
#     (4.4, 6.93, 33.1),
#     (4.31, 7.42, 33.13),
#     (4.49, 6.92, 33.65)
# ]

# data_aa = [
#     (4.26, 14.95, 37.35),
#     (4.22, 14.76, 37.84),
#     (4.23, 14.56, 37.44),
#     (4.2, 15.14, 38.58),
#     (4.13, 14.74, 37.89)
# ]

# calculate_avg_and_std(data_pa)
# calculate_avg_and_std(data_aa)

# from tm_data import *


# def generate_combined_latex_table(pat_avgs, pat_devs, pat_cvs, pam_avgs, pam_devs, pam_cvs,
#                                  aat_avgs, aat_devs, aat_cvs, aam_avgs, aam_devs, aam_cvs, algorithms):
#     table = r"""
#     \begin{table}[h!]
#     \centering
#     \caption{The means, standard variations, cofficients of variation for speedups and memory reduction by \gf, \tool, and \combined.}
#     \label{tab:exp-variation}
#     \begin{tabular}{|l|ccc|ccc|}
#     \hline
#     \textbf{Algorithm} & \multicolumn{3}{c|}{\textbf{Speedup}} & \multicolumn{3}{c|}{\textbf{Memory Reduction}} \\
#     \hline
#      & \textbf{\(\sigma\)} & \textbf{\(\mu\)} & \textbf{CV (\%)} & \textbf{\(\sigma\)} & \textbf{\(\mu\)} & \textbf{CV (\%)} \\
#     \hline
#     \multicolumn{7}{|c|}{\textbf{Points-to Analysis}} \\
#     \hline
#     """
#     for i, algo in enumerate(algorithms):
#         table += f"{algo} & {pat_avgs[i]:.3f} & {pat_devs[i]:.3f} & {pat_cvs[i]:.3f} & {pam_avgs[i]:.3f} & {pam_devs[i]:.3f} & {pam_cvs[i]:.3f} \\\\ \n    \\hline\n"
    
#     table += r"""
#     \multicolumn{7}{|c|}{\textbf{Alias Analysis}} \\
#     \hline
#     """
#     for i, algo in enumerate(algorithms):
#         table += f"{algo} & {aat_avgs[i]:.3f} & {aat_devs[i]:.3f} & {aat_cvs[i]:.3f} & {aam_avgs[i]:.3f} & {aam_devs[i]:.3f} & {aam_cvs[i]:.3f} \\\\ \n    \\hline\n"
    
#     table += r"""
#     \end{tabular}
#     \end{table}
#     """
#     return table

# algorithms = ['\\gf', '\\tool', '\\combined']

# if __name__ == '__main__':
#     print('alias analysis')
#     aat_data = [aat_1, aat_2, aat_3, aat_4, aat_5, aat_6]
#     aat_avgs, aat_devs, aat_cvs = calculate_avg_and_std(aat_data)

#     aam_data = [aam_1, aam_2, aam_3, aam_4, aam_5, aam_6]
#     aam_avgs, aam_devs, aam_cvs = calculate_avg_and_std(aam_data)


#     print('points-to analysis')
#     pat_data = [pat_1, pat_2, pat_3, pat_4, pat_5, pat_6]
#     pat_avgs, pat_devs, pat_cvs = calculate_avg_and_std(pat_data)

#     pam_data = [pam_1, pam_2, pam_3, pam_4, pam_5, pam_6]
#     pam_avgs, pam_devs, pam_cvs = calculate_avg_and_std(pam_data)
#     latex_table_points_to = generate_combined_latex_table(pat_avgs, pat_devs, pat_cvs, pam_avgs, pam_devs, pam_cvs,
#                                  aat_avgs, aat_devs, aat_cvs, aam_avgs, aam_devs, aam_cvs, algorithms)
#     print(latex_table_points_to)
