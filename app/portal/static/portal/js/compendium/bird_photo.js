// Keep the caption and source link usable if the remote image fails.
export function initializeBirdPhotos(root) {
    for (const image of root.querySelectorAll(".bird-card-photo img")) {
        const hidePhoto = () => {
            image.closest("a").hidden = true;
        };
        image.addEventListener("error", hidePhoto, { once: true });
        // The browser may have finished the request before this module loaded.
        if (image.complete && !image.naturalWidth) {
            hidePhoto();
        }
    }
}

initializeBirdPhotos(document);
