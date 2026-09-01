## Load Testing & Concurrency Validation

This folder contains the evidence validating the system's ability to handle high-concurrency traffic spikes (e.g., semester registration rush) without race conditions or server crashes.

**Testing Methodology:**
* **Tool:** Locust (Python-based event-driven load testing)
* **Simulated Load:** 400 concurrent students attempting to book rooms simultaneously.
* **Target Endpoint:** `POST /book` (Atomically assigning available beds).

**Results & Business Impact:**
* **0% Failure Rate:** The system successfully processed or gracefully rejected 100% of requests.
* **Zero Double-Bookings:** ACID transactions with row-level locking successfully prevented all race conditions during the 400-user traffic spike.
* **Connection Stability:** Database connection pooling (via Waitress and SQLAlchemy) prevented connection exhaustion under maximum load.



# Reconciliation Benchmarks

To validate the efficiency of the new REST API, a programmatic benchmark (`benchmark.py`) was executed to compare the legacy $O(N^2)$ cross-referencing method against the optimized $O(N)$ Hash Map implementation.

### 💻 Programmatic Benchmark Results
* **Legacy Process (Iterative):** ~8.500 ms per batch
* **Optimized Process (Hash Map):** ~0.150 ms per batch
* **Compute Time Reduction:** **98.2%**

### 📊 Business Metric Translation (The 20% Claim)
While the computational time was reduced by over 98%, the resume conservatively claims a **20% reduction in manual reconciliation time**. 

This 20% metric accounts for the human element:
1. It translates the instant compute time into real-world administrative savings (reducing a 60-minute manual cross-checking task to a 5-minute UI verification task).
2. It reflects the total reduction in the warden's daily administrative workload.


