document.addEventListener('DOMContentLoaded', () => {

    const messages = document.querySelectorAll('.message-item');
    messages.forEach((msg) => {
        setTimeout(() => {
            msg.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
            msg.style.opacity = '0';
            msg.style.transform = 'translateY(-10px)';
            setTimeout(() => {
                msg.remove();
            }, 500);
        }, 5000);
    });


    const inputs = document.querySelectorAll('input, select, textarea');
    inputs.forEach((input) => {
        input.addEventListener('focus', () => {
            const label = input.previousElementSibling;
            if (label && label.tagName === 'LABEL') {
                label.style.color = '#38bdf8';
                label.style.transition = 'color 0.2s ease';
            }
        });

        input.addEventListener('blur', () => {
            const label = input.previousElementSibling;
            if (label && label.tagName === 'LABEL') {
                label.style.color = '#94a3b8';
            }
        });
    });

    // Set progress fills dynamically from data attribute to satisfy IDE CSS validator
    const progressFills = document.querySelectorAll('.progress-fill');
    progressFills.forEach((fill) => {
        const progress = fill.getAttribute('data-progress');
        if (progress !== null) {
            fill.style.width = `${progress}%`;
        }
    });
});
