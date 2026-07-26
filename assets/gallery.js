(() => {
  const menu = document.querySelector('.menu-toggle');
  if (menu) {
    menu.addEventListener('click', () => {
      const nav = document.querySelector('.site-nav');
      const open = nav.classList.toggle('is-open');
      menu.setAttribute('aria-expanded', String(open));
    });
  }

  const gallery = document.querySelector('.gallery-columns');
  const selectedPanel = document.querySelector('.gallery-selected');
  if (!gallery || !selectedPanel) return;

  const photos = [...document.querySelectorAll('.photo')];
  const selectedFigure = selectedPanel.querySelector('.gallery-selected-image');
  const selectedImage = selectedPanel.querySelector('.gallery-selected-image img');
  const numbers = selectedPanel.querySelector('.gallery-selected-numbers');
  const thumbnails = selectedPanel.querySelector('[data-action="thumbnails"]');
  const closeButton = selectedPanel.querySelector('[data-action="close"]');
  const previousZone = selectedPanel.querySelector('[data-action="previous-photo"]');
  const nextZone = selectedPanel.querySelector('[data-action="next-photo"]');

  const cursorSample = document.createElement('canvas');
  const cursorContext = cursorSample.getContext('2d', { willReadFrequently: true });

  let selected = -1;
  let columns = 0;
  let cursorPoint = null;

  cursorSample.width = 1;
  cursorSample.height = 1;

  const cursor = (path, color, fallback) =>
    `url("data:image/svg+xml,${encodeURIComponent(
      `<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 18 18"><path d="${path}" fill="none" stroke="${color}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/></svg>`
    )}") 9 9, ${fallback}`;

  const arrowCursors = {
    previous: {
      dark: cursor('M11.5 3 5.5 9l6 6', '#fff', 'w-resize'),
      light: cursor('M11.5 3 5.5 9l6 6', '#555', 'w-resize'),
    },
    next: {
      dark: cursor('M6.5 3 12.5 9l-6 6', '#fff', 'e-resize'),
      light: cursor('M6.5 3 12.5 9l-6 6', '#555', 'e-resize'),
    },
  };

  // Detect touch devices instead of guessing from screen width.
  // This works in portrait and landscape.
  const isTouchDevice = () =>
    window.matchMedia('(pointer: coarse)').matches ||
    window.matchMedia('(hover: none)').matches ||
    navigator.maxTouchPoints > 0;

  const useFullscreenViewer = () =>
    isTouchDevice();

  const reveal = (image) =>
    image.decode().catch(() => {}).finally(() => image.classList.add('is-loaded'));

const sizeSelection = (image = selectedImage) => {
  if (selected < 0 || !image.naturalWidth) return;

  const landscapeTouch =
    useFullscreenViewer() &&
    window.innerWidth > window.innerHeight;

  if (useFullscreenViewer()) {
    selectedFigure.style.width = '100vw';
    selectedFigure.style.height = '100vh';

    if (landscapeTouch) {
      const ratio = image.naturalWidth / image.naturalHeight;

      const margin = 24;

      const maxHeight = window.innerHeight - margin * 2;
      const maxWidth = window.innerWidth - margin * 2;

      let width = maxHeight * ratio;
      let height = maxHeight;

      if (width > maxWidth) {
        width = maxWidth;
        height = width / ratio;
      }

      selectedFigure.style.setProperty(
        '--selected-image-width',
        `${width}px`
      );

      selectedFigure.style.setProperty(
        '--selected-image-height',
        `${height}px`
      );

      return;
    }

    selectedFigure.style.removeProperty('--selected-image-width');
    selectedFigure.style.removeProperty('--selected-image-height');
    selectedFigure.style.removeProperty('--selected-next-zone-width');

    return;
  }

  const ratio = image.naturalWidth / image.naturalHeight;

  const width = Math.min(
    window.innerWidth - 233,
    (window.innerHeight - 46) * ratio
  );

  selectedFigure.style.width = `${Math.max(1, width)}px`;
  selectedFigure.style.height = `${Math.max(1, width / ratio)}px`;

  requestAnimationFrame(() => {
    const rect = selectedFigure.getBoundingClientRect();

    selectedFigure.style.setProperty(
      '--selected-next-zone-width',
      `${Math.max(
        rect.width / 2,
        window.innerWidth - (rect.left + rect.width / 2)
      )}px`
    );
  });
};

  const renderSelection = (index) => {
    selected = ((index % photos.length) + photos.length) % photos.length;

    const current = photos[selected].querySelector('img');

    selectedImage.src = current.src;
    selectedImage.alt = current.alt;

    if (!cursorPoint) selectedFigure.dataset.cursorTone = 'dark';

    sizeSelection(current);

    selectedImage.decode().catch(() => {}).finally(() => {
      sizeSelection();

      if (cursorPoint) {
        requestAnimationFrame(() => updateCursorTone(cursorPoint));
      }
    });

    photos.forEach((photo, i) =>
      photo.classList.toggle('is-selected', i === selected)
    );

    numbers.querySelectorAll('button').forEach((button, i) => {
      button.setAttribute(
        'aria-current',
        i === selected ? 'page' : 'false'
      );
    });

    selectedPanel.hidden = false;
    gallery.hidden = true;
    if (useFullscreenViewer()) {
      selectedPanel.style.pointerEvents = 'auto';
      selectedFigure.style.pointerEvents = 'auto';
    }
  };

  const updateCursorTone = (event) => {
    if (!selectedImage.naturalWidth || !cursorContext) return;

    const rect = selectedImage.getBoundingClientRect();
    const direction =
      event.currentTarget === previousZone ? 'previous' : 'next';

    if (
      event.clientX < rect.left ||
      event.clientX > rect.right ||
      event.clientY < rect.top ||
      event.clientY > rect.bottom
    ) {
      selectedFigure.dataset.cursorTone = 'light';
      event.currentTarget.style.cursor =
        arrowCursors[direction].light;
      return;
    }

    const x = Math.floor(
      ((event.clientX - rect.left) / rect.width) *
      selectedImage.naturalWidth
    );

    const y = Math.floor(
      ((event.clientY - rect.top) / rect.height) *
      selectedImage.naturalHeight
    );

    try {
      cursorContext.drawImage(selectedImage, x, y, 1, 1, 0, 0, 1, 1);

      const [r, g, b] =
        cursorContext.getImageData(0, 0, 1, 1).data;

      const luminance =
        0.2126 * r +
        0.7152 * g +
        0.0722 * b;

      const tone = luminance >= 128 ? 'light' : 'dark';

      selectedFigure.dataset.cursorTone = tone;
      event.currentTarget.style.cursor =
        arrowCursors[direction][tone];

    } catch {
      selectedFigure.dataset.cursorTone = 'dark';
      event.currentTarget.style.cursor =
        arrowCursors[direction].dark;
    }
  };

  const rememberCursor = (event) => {
    if (event.pointerType === 'touch') return;

    cursorPoint = {
      clientX: event.clientX,
      clientY: event.clientY,
      currentTarget: event.currentTarget,
    };

    updateCursorTone(cursorPoint);
  };

  const showThumbnails = () => {
    selected = -1;
    selectedPanel.hidden = true;
    gallery.hidden = false;

    photos.forEach(photo =>
      photo.classList.remove('is-selected')
    );
  };

  const layout = () => {
    const count = Math.max(
      1,
      Math.floor((gallery.clientWidth + 14) / 444)
    );

    if (count === columns) return;

    columns = count;

    gallery.style.setProperty('--gallery-columns', count);

    const heights = Array(count).fill(0);

    const containers = heights.map(() => {
      const column = document.createElement('div');
      column.className = 'gallery-column';
      return column;
    });

    photos.forEach(photo => {
      const image = photo.querySelector('img');

      const height = image.naturalWidth
        ? image.naturalHeight / image.naturalWidth
        : 1;

      const target = heights.indexOf(Math.min(...heights));

      containers[target].append(photo);
      heights[target] += height;
    });

    gallery.replaceChildren(...containers);
  };

  photos.forEach((photo, i) => {
    reveal(photo.querySelector('img'));

    photo.addEventListener('click', () =>
      renderSelection(i)
    );

    const button = document.createElement('button');
    button.type = 'button';
    button.textContent = i + 1;

    button.addEventListener('click', () =>
      renderSelection(i)
    );

    numbers.append(button);
  });

  thumbnails.addEventListener('click', showThumbnails);


  if (closeButton) {
    closeButton.addEventListener('click', showThumbnails);
  }

  selectedPanel.addEventListener('click', event => {
    if (!useFullscreenViewer() || selected < 0) return;

    const clickedInsidePhoto =
      event.target.closest('.gallery-selected-image img');

    const clickedControl =
      event.target.closest('button');

    if (!clickedInsidePhoto && !clickedControl) {
      showThumbnails();
    }
  });

  previousZone.addEventListener('click', () => {
    renderSelection(selected - 1);
  });

  nextZone.addEventListener('click', () => {
    renderSelection(selected + 1);
  });

  previousZone.addEventListener('pointermove', rememberCursor);
  nextZone.addEventListener('pointermove', rememberCursor);

  window.addEventListener('keydown', event => {
    if (selectedPanel.hidden || selected < 0) return;

    if (event.key === 'ArrowLeft') {
      event.preventDefault();
      renderSelection(selected - 1);
    } else if (event.key === 'ArrowRight') {
      event.preventDefault();
      renderSelection(selected + 1);
    } else if (event.key === 'Escape') {
      showThumbnails();
    }
  });

  window.addEventListener('resize', () => {
    clearTimeout(window.galleryResizeTimer);

    window.galleryResizeTimer = setTimeout(() => {
      layout();
      sizeSelection();
    }, 100);
  });

  let touchStartX = 0;
  let touchStartY = 0;
  let touchActive = false;

  const SWIPE_THRESHOLD = 40;

  selectedFigure.addEventListener('touchstart', event => {
  if (!useFullscreenViewer() || event.touches.length !== 1 || selected < 0) {
    return;
  }

    touchStartX = event.touches[0].clientX;
    touchStartY = event.touches[0].clientY;
    touchActive = true;
  }, { passive: true });

  selectedFigure.addEventListener('touchmove', event => {
    if (!touchActive || event.touches.length !== 1) return;

    const deltaX =
      event.touches[0].clientX - touchStartX;

    const deltaY =
      event.touches[0].clientY - touchStartY;

    if (Math.abs(deltaX) > Math.abs(deltaY)) {
      event.preventDefault();
    }

  }, { passive: false });

  selectedFigure.addEventListener('touchend', event => {
    if (!touchActive) return;

    touchActive = false;

    const touch = event.changedTouches[0];

    const deltaX =
      touch.clientX - touchStartX;

    const deltaY =
      touch.clientY - touchStartY;

    if (
      Math.abs(deltaX) > SWIPE_THRESHOLD &&
      Math.abs(deltaX) > Math.abs(deltaY)
    ) {
      renderSelection(
        deltaX < 0 ? selected + 1 : selected - 1
      );
    }

  }, { passive: true });

  selectedFigure.addEventListener('touchcancel', () => {
    touchActive = false;
  }, { passive: true });

  Promise.all(
    photos.map(photo =>
      photo.querySelector('img').decode().catch(() => {})
    )
  ).then(() => {
    columns = 0;
    layout();
  });

  layout();
})();