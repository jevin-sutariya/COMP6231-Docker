import pandas as pd
from mpi4py import MPI

comm = MPI.COMM_WORLD
size = comm.Get_size()
rank = comm.Get_rank()

dataset = 'titanic.csv'

"""
Master worker (with rank 0) is responsible for distributes the workload evenly 
between slave workers.
"""
def distribute_rows(n_rows: int, n_processes):
    reading_info = []
    chunk_size = n_rows // n_processes
    skip_rows = 1
    for i in range(n_processes):
        if i == n_processes - 1:  # Last process takes the remaining rows
            reading_info.append([n_rows - skip_rows + 1, skip_rows])
        else:
            reading_info.append([chunk_size, skip_rows])
            skip_rows += chunk_size
    return reading_info

# Get the total number of rows in the dataset
with open(dataset, "r", encoding='utf-8') as file:
    total_rows = sum(1 for line in file) - 1  # Exclude the header row

slave_workers = size - 1
chunk_distribution = distribute_rows(n_rows=total_rows, n_processes=slave_workers)

# distribute tasks to slaves
for worker in range(1, size):
    chunk_to_process = worker-1
    comm.send(chunk_distribution[chunk_to_process], dest=worker)

# receive and aggregate results from slave
results = []
for worker in (range(1, size)):  # receive
    result = comm.recv(source=worker)
    results.append(result)
    print(f'received from Worker slave {worker}')

out = {}
for r in results:
    for key, value in r.to_dict().items():
        if key in out:
            out[key] = out[key] + value
        else:
            out[key] = value

sorted_out = dict(sorted(out.items(), key=lambda item: item[1], reverse=True))
print(sorted_out, '\ndone.')
