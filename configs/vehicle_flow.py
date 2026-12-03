from pyservicemaker import (
    Pipeline, Flow, Probe, BatchMetadataOperator, RenderMode
)

from db_writer import DatabaseWriter


class AnalyticsProbe(BatchMetadataOperator):

    def __init__(self, database_writer):
        super().__init__()
        self.database_writer = database_writer
        self.seen_crossings = set()

    def handle_metadata(self, batch_meta):

        for frame_meta in batch_meta.frame_items:

            # Read line-crossing metadata for each detected vehicle
            for obj_meta in frame_meta.object_items:

                for user_meta in obj_meta.nvdsanalytics_obj_items:
                    analytics = user_meta.as_nvdsanalytics_obj()

                    if analytics and analytics.lc_status:

                        for line_label in analytics.lc_status:

                            event_key = (
                                obj_meta.object_id,
                                line_label
                            )

                            # Avoid reporting the same crossing twice
                            if event_key in self.seen_crossings:
                                continue

                            self.seen_crossings.add(event_key)

                            direction = (
                                analytics.dir_status or line_label
                            )

                            print(
                                f"NEW VEHICLE CROSSING | "
                                f"Tracking ID: {obj_meta.object_id} | "
                                f"Line: {line_label} | "
                                f"Direction: {direction}",
                                flush=True
                            )

                            # Send event to the background DB worker
                            self.database_writer.enqueue(
                                tracking_id=obj_meta.object_id,
                                line_label=line_label,
                                direction=direction
                            )


# Start the asynchronous database writer
database_writer = DatabaseWriter()
database_writer.start()

# Build the DeepStream pipeline
pipeline = Pipeline("vehicle-analytics")

flow = Flow(pipeline).batch_capture(
    "/workspace/configs/rtsp_source.yaml"
)

flow = flow.infer(
    config="/workspace/configs/vehicle_infer.txt",
    unique_id=1,
    batch_size=1,
    model_engine_file="/workspace/models/resnet18_trafficcamnet_pruned.onnx_b1_gpu0_fp16.engine"
)

flow = flow.track(
    ll_config_file="/workspace/configs/config_tracker_NvDCF_perf.yml",
    ll_lib_file="/opt/nvidia/deepstream/deepstream-9.2/lib/libnvds_nvmultiobjecttracker.so",
    user_meta_pool_size=64
)

flow = flow.analyze(
    "/workspace/configs/vehicle_analytics.txt"
)

flow = flow.attach(
    what=Probe(
        "analytics_probe",
        AnalyticsProbe(database_writer)
    )
)

flow.render(
    mode=RenderMode.DISCARD,
    enable_osd=False
)

print("Starting vehicle analytics pipeline...", flush=True)

try:
    pipeline.start()
    print("Pipeline running. Press ENTER to stop cleanly.", flush=True)
    input()

except KeyboardInterrupt:
    print("\nCtrl+C received.", flush=True)

finally:
    print("Stopping DeepStream pipeline...", flush=True)
    pipeline.stop()
    pipeline.wait()

    print("Stopping database writer...", flush=True)
    database_writer.stop()

    print("Pipeline and database writer stopped.", flush=True)
