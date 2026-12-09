import { useEffect, useState } from "react";

function App() {
  const [videos, setVideos] = useState([]);
  const [file, setFile] = useState(null);
  const [caption, setCaption] = useState("");
  const [message, setMessage] = useState("");

  const fetchVideos = () => {
    fetch("/api/videos")
      .then((response) => response.json())
      .then((data) => setVideos(data))
      .catch((error) => console.error("Error fetching videos:", error));
  };

  useEffect(() => {
    fetchVideos();
  }, []);

  const uploadVideo = async (event) => {
    event.preventDefault();

    if (!file) {
      setMessage("Please select a video.");
      return;
    }

    const formData = new FormData();
    formData.append("file", file);
    formData.append("user_id", "1");
    formData.append("caption", caption);

    try {
      const response = await fetch("/api/videos/upload", {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        throw new Error("Upload failed.");
      }

      setMessage("Video uploaded successfully!");
      setFile(null);
      setCaption("");
      event.target.reset();
      fetchVideos();
    } catch (error) {
      setMessage(error.message);
    }
  };

  return (
    <div>
      <h1>Video Sharing Platform</h1>

      <h2>Upload a Video</h2>

      <form onSubmit={uploadVideo}>
        <input
          type="file"
          accept="video/*"
          onChange={(event) => setFile(event.target.files[0])}
        />

        <input
          type="text"
          placeholder="Enter a caption"
          value={caption}
          onChange={(event) => setCaption(event.target.value)}
        />

        <button type="submit">Upload Video</button>
      </form>

      <p>{message}</p>

      <h2>Video Feed</h2>

      {videos.map((video) => (
        <VideoPlayer key={video.video_id} video={video} />
      ))}
    </div>
  );
}

function VideoPlayer({ video }) {
  const [videoUrl, setVideoUrl] = useState("");

  useEffect(() => {
    fetch(`/api/videos/${video.video_id}/play`)
      .then((response) => response.json())
      .then((data) => setVideoUrl(data.video_url))
      .catch((error) => console.error("Error loading video:", error));
  }, [video.video_id]);

  return (
    <div>
      <h3>{video.caption}</h3>
      {videoUrl && <video src={videoUrl} controls width="500" />}
    </div>
  );
}

export default App;