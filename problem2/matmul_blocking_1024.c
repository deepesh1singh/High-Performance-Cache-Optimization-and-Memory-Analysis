#include <stdio.h>
#include <stdlib.h>
#include <time.h>

#define N 1024
#define B 32

double Y[N][N], Z[N][N], X[N][N];

int main() {
    // Fill Y and Z with random values
    srand(42);
    for (int i = 0; i < N; i++)
        for (int j = 0; j < N; j++) {
            Y[i][j] = (double)rand() / RAND_MAX;
            Z[i][j] = (double)rand() / RAND_MAX;
            X[i][j] = 0.0;
        }

    struct timespec start, end;
    clock_gettime(CLOCK_MONOTONIC, &start);

    for (int ii = 0; ii < N; ii += B)
        for (int kk = 0; kk < N; kk += B)
            for (int jj = 0; jj < N; jj += B)
                for (int i = ii; i < ii + B; i++)
                    for (int k = kk; k < kk + B; k++) {
                        double yik = Y[i][k];
                        for (int j = jj; j < jj + B; j++)
                            X[i][j] += yik * Z[k][j];
                    }

    clock_gettime(CLOCK_MONOTONIC, &end);

    double elapsed = (end.tv_sec - start.tv_sec) +
                     (end.tv_nsec - start.tv_nsec) / 1e9;

    printf("Blocked matrix multiplication time: %f seconds\n", elapsed);
    // IMPORTANT: print result so compiler does not optimize away the computation
    printf("Ignore: C[0][0] = %f\n", X[0][0]);

    return 0;
}
