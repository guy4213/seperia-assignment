document.addEventListener('DOMContentLoaded', function () {
    var galleryButtons = document.querySelectorAll('.gallery-btn');

    galleryButtons.forEach(function (button) {
        button.addEventListener('click', function () {
            var id = button.getAttribute('data-id');
            var images = JSON.parse(button.getAttribute('data-images') || '[]');
            var galleryRow = document.getElementById('gallery-' + id);

            var isVisible = galleryRow.style.display !== 'none';

            // Hide all open gallery rows first
            document.querySelectorAll('.gallery-row').forEach(function (row) {
                row.style.display = 'none';
            });

            // Toggle: if this gallery was already open, leave it closed
            if (isVisible) {
                return;
            }

            var container = document.getElementById('gallery-container-' + id);

            if (!images.length) {
                container.innerHTML = 'No images available.';
            } else {
                var html = '';
                images.slice(0, 3).forEach(function (src) {
                    html += '<img src="' + src + '" style="width:200px; height:150px; object-fit:cover; border-radius:8px; margin:8px;">';
                });
                container.innerHTML = html;
            }

            galleryRow.style.display = '';
        });
    });
});
