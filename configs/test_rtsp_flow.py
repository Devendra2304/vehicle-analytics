from pyservicemaker import Pipeline, Flow, RenderMode

pipeline = Pipeline("vehicle-rtsp-test")

flow = Flow(pipeline).batch_capture(
    "/workspace/configs/rtsp_source.yaml"
)

flow.render(
    mode=RenderMode.STREAM,
    rtsp_mount_point="/flow-test",
    rtsp_port=8557,
    width=1920,
    height=1080,
    sync=False
)

print("Starting RTSP Flow API test...")
flow()
