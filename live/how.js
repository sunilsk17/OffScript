// The short "how to use it" video, over the New test page. It stops when it is closed.
{
  const how = document.getElementById("how"), film = document.getElementById("how-film");
  document.getElementById("how-open").onclick = () => { how.showModal(); film.play().catch(() => {}); };
  document.getElementById("how-close").onclick = () => how.close();
  how.onclick = event => { if (event.target === how) how.close(); };      // a click beside the video
  how.onclose = () => film.pause();
}
