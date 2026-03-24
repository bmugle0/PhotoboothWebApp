const videos = document.querySelectorAll('.gallery_item');
const popup = document.getElementById('sharingbackdrop');
const popup_video = document.getElementById('sharingvideo');
const download_button = document.getElementById('downloadvideo');
const qr_code = document.getElementById("qrcode");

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
        qr_code.src = "/api/generate-qr" + path

        popup.showPopover();
    });
});

popup.addEventListener('beforetoggle', (event) => {
    if (event.newState === "closed") {
        popup_video.pause()
        popup_video.currentTime = 0;
    }
});