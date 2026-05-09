#include <stdio.h>
#include <stdlib.h>
#include <time.h>

#define N 4096

double A[N][N];

int main() {
    // Fill matrix with random values
    srand(42);
    for (int i = 0; i < N; i++)
        for (int j = 0; j < N; j++)
            A[i][j] = (double)rand() / RAND_MAX;

    struct timespec start, end;
    clock_gettime(CLOCK_MONOTONIC, &start);

    double sum = 0.0;
    for (int j = 0; j < N; j++)
        for (int i = 0; i < N; i++)
            sum += A[i][j];

    clock_gettime(CLOCK_MONOTONIC, &end);

    double elapsed = (end.tv_sec - start.tv_sec) +
                     (end.tv_nsec - start.tv_nsec) / 1e9;

    printf("Column-major traversal time: %f seconds\n", elapsed);
    // IMPORTANT: print result so compiler does not optimize away the computation
    printf("Ignore: %.6f\n", sum);

    return 0;
}
