# StaticAnalysis_Validation

## Python Commands (from readme.pdf):

- Generate JSON Files
```bash
python py/gen_json.py -id res
```

### RQ 1
- Dump Classes & Reachable Methods
```bash
python py/dump_info.py
```
- Print Tables 2 & 3
```bash
python py/read_json.py tab23 tab
```

### RQ 2
- Reproduce Fig 9 & 10
```bash
python py/read_json.py ne_red tab
```

### RQ 3
- Reproduce Fig 12
```bash
python py/read_json.py sum_red tab
```
- Reproduce Fig 13
```bash
python py/read_json.py aq_spu tab
```
- Reproduce Fig 14
```bash
python py/read_json.py mem_red tab
```
- Reproduce Table 4
```bash
python py/read_json.py scale tab
```


### RQ 4
- Reproduce Fig 15
```bash
python py/read_json.py bc_spu 1 tab
```
- Reproduce Table 5
```bash
python py/read_json.py bc_edge 1 tab
```

