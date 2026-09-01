"""Locust workload for the student room-allocation flow.

Run with:
    locust -f Evidence/load-testing/locustfile.py --host http://127.0.0.1:5000
"""

from itertools import count

from locust import HttpUser, between, task


# The app requires roll numbers in the form ``24CS1001``. There are 9,000
# usable four-digit suffixes in this test range (1000–9999); cycle safely after
# that instead of generating the invalid five-digit value ``24CS10000``.
ROLL_NUMBER_SEQUENCE = count(1000)
ROLL_NUMBER_START = 1000
ROLL_NUMBER_COUNT = 9000


class StudentUser(HttpUser):
    """A student submitting an allocation request through the public form."""

    wait_time = between(1, 3)

    @staticmethod
    def next_roll_number() -> str:
        """Return a valid roll number, unique for the first 9,000 requests."""
        request_number = next(ROLL_NUMBER_SEQUENCE)
        suffix = ROLL_NUMBER_START + (
            request_number - ROLL_NUMBER_START
        ) % ROLL_NUMBER_COUNT
        return f"24CS{suffix:04d}"

    @task
    def book_room(self) -> None:
        roll_number = self.next_roll_number()
        form_data = {
            "student_id": roll_number,
            "student_name": f"Load Test Student {roll_number}",
        }

        # /book accepts form data (not JSON) and atomically chooses the next
        # available room; clients cannot request a specific room such as ROOM_101.
        with self.client.post("/book", data=form_data, catch_response=True) as response:
            if response.status_code == 200:
                response.success()
            elif response.status_code == 409:
                # Expected once all beds are allocated. The request was rejected
                # cleanly rather than allowing an overbooking or a server error.
                response.success()
            else:
                response.failure(
                    f"Unexpected HTTP {response.status_code}: "
                    f"{response.text[:200]}"
                )
