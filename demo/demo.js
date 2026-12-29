// The buttons jump to a part of the video.
const film = document.getElementById("film");
for (const jump of document.querySelectorAll(".jump")) jump.onclick = () => { film.currentTime = Number(jump.dataset.at); film.play(); film.scrollIntoView({ block: "nearest" }); };
