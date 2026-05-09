#include <stdio.h>
#include <stdlib.h>
#include <time.h>

#define N 1024

double Y[N][N], Z[N][N], X[N][N];

int main() {
    // Fill Y and Z with random values
    srand(42);
    for (int i = 0; i < N; i++)
        for (int j = 0; j < N; j++) {
            X[i][j] = 0.0;
            Y[i][j] = (double)rand() / RAND_MAX;
            Z[i][j] = (double)rand() / RAND_MAX;
        }

    struct timespec start, end;
    clock_gettime(CLOCK_MONOTONIC, &start);

    for (int i = 0; i < N; i++)
        for (int j = 0; j < N; j++)
            for (int k = 0; k < N; k++)
                X[i][j] += Y[i][k] * Z[k][j];
    
    clock_gettime(CLOCK_MONOTONIC, &end);

    double elapsed = (end.tv_sec - start.tv_sec) +
                     (end.tv_nsec - start.tv_nsec) / 1e9;

    printf("Naive matrix multiplication time: %f seconds\n", elapsed);
    // IMPORTANT: print result so compiler does not optimize away the computation
    printf("Ignore: C[0][0] = %f\n", X[0][0]);

    return 0;
}
