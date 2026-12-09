from locust import HttpUser, task, between


class VideoPlatformUser(HttpUser):
    wait_time = between(1, 3)

    @task(3)
    def browse_videos(self):
        self.client.get("/api/videos", name="/api/videos")

    @task(1)
    def play_video(self):
        self.client.get("/api/videos/13/play", name="/api/videos/[id]/play")
