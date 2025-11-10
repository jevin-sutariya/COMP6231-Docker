import pandas as pd
from mpi4py import MPI

comm = MPI.COMM_WORLD
size = comm.Get_size()
rank = comm.Get_rank()

chunk_to_process = comm.recv()
print(f'Worker {rank} is assigned chunk info {chunk_to_process} {dataset}')
df = pd.read_csv(dataset, nrows=chunk_to_process[0], skiprows=chunk_to_process[1], header=None)
result = df.iloc[:, :1].value_counts()
print(f'Worker slave {rank} is done. Sending back to master')
comm.send(result, dest=0)