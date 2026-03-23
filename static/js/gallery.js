const videos = document.querySelectorAll('.gallery_item');

videos.forEach(video => {

    video.addEventListener('mouseenter', () => {
        video.play();
    });
    
    video.addEventListener('mouseleave', () => {
        video.pause();
        video.currentTime = 0;
    });

    video.addEventListener('click', () => {
        popup = document.getElementById('sharingbackdrop');
        popup_video = document.getElementById('sharingvideo');
        download_button = document.getElementById('downloadvideo');
        qr_code = document.getElementById("qrcode");

        video_path = video.currentSrc;
        popup_video.src = video_path;
        download_button.href = video_path;

        urlObj = new URL(video_path)
        path = urlObj.pathname
        qr_code.src = "/api/generate-qr" + path

        popup.showPopover();
    });
});