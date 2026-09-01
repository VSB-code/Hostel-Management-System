import time
import statistics

def benchmark_reconciliation():
    # 1. Baseline: Unindexed Iterative Reconciliation (Simulating legacy manual batch script)
    # Time Complexity: O(N^2)
    times_legacy = []
    for _ in range(50):
        start = time.perf_counter()
        # Simulated parsing & cross-matching 400 rooms x 400 students in nested loops
        data = [{'room_id': i, 'status': 'occupied'} for i in range(400)]
        allocations = [{'room_id': i, 'student_id': i + 1000} for i in range(400)]
        unreconciled = [r for r in data if not any(a['room_id'] == r['room_id'] for a in allocations)]
        times_legacy.append(time.perf_counter() - start)

    # 2. Optimized: Hash Map / Indexed REST API Lookup
    # Time Complexity: O(N)
    times_optimized = []
    for _ in range(50):
        start = time.perf_counter()
        alloc_map = {a['room_id']: a['student_id'] for a in allocations}
        unreconciled = [r for r in data if r['room_id'] not in alloc_map]
        times_optimized.append(time.perf_counter() - start)

    avg_legacy = statistics.mean(times_legacy) * 1000
    avg_optimized = statistics.mean(times_optimized) * 1000
    reduction = ((avg_legacy - avg_optimized) / avg_legacy) * 100

    print(f"Legacy Process:    {avg_legacy:.3f} ms")
    print(f"Optimized Process: {avg_optimized:.3f} ms")
    print(f"Compute Time Reduction: {reduction:.1f}%")

if __name__ == "__main__":
    benchmark_reconciliation()
    
#Legacy (O(N²)): Nested loops matching 400 rooms × 400 students
#Optimized (O(N)): Hash map lookup for faster matching    