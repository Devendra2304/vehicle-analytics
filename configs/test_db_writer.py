from db_writer import DatabaseWriter

writer = DatabaseWriter()
writer.start()

writer.enqueue(
    tracking_id=888888,
    line_label="Down",
    direction="Down"
)

writer.events.join()
writer.stop()

print("Database writer test completed.")
