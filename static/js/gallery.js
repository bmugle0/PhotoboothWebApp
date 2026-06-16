let videos = document.querySelectorAll('.gallery_item');
const popup = document.getElementById('sharingbackdrop');
const popup_video = document.getElementById('sharingvideo');
const download_button = document.getElementById('downloadvideo');
const qr_code = document.getElementById("qrcode");
const gallery = document.querySelector('.container');

const evtSource = new EventSource(`/stream?event_code=${EVENT_CODE}`);

evtSource.addEventListener("new_video", (e) => {
    console.log("Received a new video")
    const data = JSON.parse(e.data);
    addVideoTile(data);
})

evtSource.addEventListener("connected", () => {
    console.log("Connected to SSE");
})

videos.forEach(video => {

    video.addEventListener('mouseenter', () => {
        video.play();
    });
    
    video.addEventListener('mouseleave', () => {
        video.pause();
        video.currentTime = 0;
    });

    video.addEventListener('click', () => {

        video_path = video.dataset.src;
        popup_video.src = video_path;
        download_button.href = video_path;

        urlObj = new URL(video_path, window.location.origin)
        path = urlObj.pathname
        qr_code.src = "/qr" + path + ".png"

        popup.showPopover();
    });
});

popup.addEventListener('beforetoggle', (event) => {
    if (event.newState === "closed") {
        popup_video.pause()
        popup_video.currentTime = 0;
    }
});

function addVideoTile(data) {
    const tile = document.createElement("div");

    tile.innerHTML = `
        <video 
            muted
            loop 
            width="250" 
            class="gallery_item"
            src="${data.thumbnail}"
            data-src="${data.video}"
        ></video>
    `;

    gallery.prepend(tile);
    
    attachTileHandlers(tile);
}

function attachTileHandlers(tile) {
    const video = tile.querySelector('video');

    video.addEventListener('mouseenter', () => {
        video.play();
    });
    
    video.addEventListener('mouseleave', () => {
        video.pause();
        video.currentTime = 0;
    });

    video.addEventListener('click', () => {

        video_path = video.dataset.src;
        popup_video.src = video_path;
        download_button.href = video_path;

        urlObj = new URL(video_path, window.location.origin)
        path = urlObj.pathname
        qr_code.src = "/qr" + path + ".png"

        popup.showPopover();
    });
}