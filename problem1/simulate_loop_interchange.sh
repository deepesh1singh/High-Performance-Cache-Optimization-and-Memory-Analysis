#!/usr/bin/bash

LOG=simulation_loop_interchange.log

# Remove old log file
rm -f $LOG

for N in 1024 2048 4096 8192; do
    echo "# Results for N = $N" >> $LOG

    # Compile the files
    gcc -O0 -o cmajor_O0 column_major_$N.c >> $LOG 2>&1
    gcc -O0 -o rmajor_O0 row_major_$N.c >> $LOG 2>&1

    gcc -O3 -march=native -fopt-info-vec -o cmajor_O3 column_major_$N.c >> $LOG 2>&1
    gcc -O3 -march=native -fopt-info-vec -o rmajor_O3 row_major_$N.c >> $LOG 2>&1

    # Execute and generate results
    echo "# Column major results (-O0)" >> $LOG
    perf stat -e cache-references,cache-misses ./cmajor_O0 >> $LOG 2>&1

    echo "# Column major results (-O3)" >> $LOG
    perf stat -e cache-references,cache-misses ./cmajor_O3 >> $LOG 2>&1

    echo "# Row major results (-O0)" >> $LOG
    perf stat -e cache-references,cache-misses ./rmajor_O0 >> $LOG 2>&1

    echo "# Row major results (-O3)" >> $LOG
    perf stat -e cache-references,cache-misses ./rmajor_O3 >> $LOG 2>&1

done

echo -e "\nSimulation results present in $LOG\n"
exit
