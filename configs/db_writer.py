import os
import uuid
import queue
import threading
import psycopg2


class DatabaseWriter:

    def __init__(self):
        self.events = queue.Queue(maxsize=1000)
        self.session_id = str(uuid.uuid4())
        self.thread = None
        self.ready = threading.Event()
        self.startup_error = None

    def start(self):
        self.thread = threading.Thread(
            target=self._worker,
            name="database-writer",
            daemon=False
        )
        self.thread.start()
        self.ready.wait()

        if self.startup_error:
            raise RuntimeError(
                f"Database worker could not connect: {self.startup_error}"
            )

        print(
            f"Database writer started. Session ID: {self.session_id}",
            flush=True
        )

    def enqueue(self, tracking_id, line_label, direction):
        event = (
            self.session_id,
            int(tracking_id),
            line_label,
            direction
        )

        try:
            self.events.put_nowait(event)
        except queue.Full:
            print("WARNING: Database event queue is full!", flush=True)

    def _worker(self):
        conn = None

        try:
            conn = psycopg2.connect(
                host=os.environ["DB_HOST"],
                port=os.environ["DB_PORT"],
                dbname=os.environ["DB_NAME"],
                user=os.environ["DB_USER"],
                password=os.environ["DB_PASSWORD"]
            )

            self.ready.set()

            while True:
                event = self.events.get()

                try:
                    if event is None:
                        break

                    with conn:
                        with conn.cursor() as cur:
                            cur.execute(
                                """
                                INSERT INTO vehicle_crossing_events
                                    (session_id, tracking_id,
                                     line_label, direction)
                                VALUES (%s, %s, %s, %s)
                                ON CONFLICT
                                    (session_id, tracking_id, line_label)
                                DO NOTHING
                                RETURNING event_id
                                """,
                                event
                            )

                            result = cur.fetchone()

                            if result:
                                print(
                                    f"DB SAVED | Event ID: {result[0]} | "
                                    f"Tracking ID: {event[1]} | "
                                    f"Line: {event[2]}",
                                    flush=True
                                )
                            else:
                                print(
                                    f"DB DUPLICATE IGNORED | "
                                    f"Tracking ID: {event[1]} | "
                                    f"Line: {event[2]}",
                                    flush=True
                                )

                except Exception as error:
                    print(f"DATABASE INSERT ERROR: {error}", flush=True)

                finally:
                    self.events.task_done()

        except Exception as error:
            self.startup_error = error
            self.ready.set()

        finally:
            if conn is not None:
                conn.close()

    def stop(self):
        self.events.put(None)
        self.events.join()
        self.thread.join()
        print("Database writer stopped.", flush=True)
