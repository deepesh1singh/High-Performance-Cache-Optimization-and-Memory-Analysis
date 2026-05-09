#!/usr/bin/bash

LOG=simulation_cache_blocking.log

# Remove old log file
rm -f $LOG

for N in 1024 2048 4096 8192; do
    echo "# Results for N = $N, B = 32" >> $LOG

    # Compile the files
    gcc -O0 -o naive_O0 matmul_naive_$N.c >> $LOG 2>&1
    gcc -O0 -o blocking_O0 matmul_blocking_$N.c >> $LOG 2>&1

    gcc -O3 -march=native -fopt-info-vec -o naive_O3 matmul_naive_$N.c >> $LOG 2>&1
    gcc -O3 -march=native -fopt-info-vec -o blocking_O3 matmul_blocking_$N.c >> $LOG 2>&1

    # Execute and generate results
    echo "# Naive results (-O0)" >> $LOG
    perf stat -e cache-references,cache-misses ./naive_O0 >> $LOG 2>&1

    echo "# Naive results (-O3)" >> $LOG
    perf stat -e cache-references,cache-misses ./naive_O3 >> $LOG 2>&1

    echo "# Blocking results (-O0)" >> $LOG
    perf stat -e cache-references,cache-misses ./blocking_O0 >> $LOG 2>&1

    echo "# Blocking results (-O3)" >> $LOG
    perf stat -e cache-references,cache-misses ./blocking_O3 >> $LOG 2>&1

done

echo -e "\nSimulation results present in $LOG\n"
exit
