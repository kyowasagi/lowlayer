/* ============================================================
   editor.js — LowLayer course editor
   ============================================================ */

/* ----------------------------------------------------------
   1. CURSOR TRACKING
   We track the last focused lesson <textarea> and its cursor
   position so the "Insert at lesson cursor" button can insert
   Markdown at exactly the right spot.
   ---------------------------------------------------------- */

let activeLessonTextarea = null;   // the textarea element
let activeCursorStart   = null;    // selectionStart at blur time
let activeCursorEnd     = null;    // selectionEnd   at blur time

/**
 * Call this once on DOMContentLoaded AND whenever a new lesson
 * card is added dynamically, so every textarea is tracked.
 */
function bindTextareaTracking(root = document) {
  root.querySelectorAll('textarea[name*="-content"]').forEach(ta => {
    if (ta.dataset.tracked) return;   // avoid double-binding
    ta.dataset.tracked = 'true';

    ta.addEventListener('focus', () => {
      activeLessonTextarea = ta;
      // Restore cursor info in case the user just tabbed back in
      activeCursorStart = ta.selectionStart;
      activeCursorEnd   = ta.selectionEnd;
    });

    ta.addEventListener('blur', () => {
      // Persist the last known cursor position before focus leaves
      activeCursorStart = ta.selectionStart;
      activeCursorEnd   = ta.selectionEnd;
      // NOTE: we keep activeLessonTextarea set so the insert button
      //       still knows which textarea was last active.
    });

    ta.addEventListener('keyup', () => {
      activeCursorStart = ta.selectionStart;
      activeCursorEnd   = ta.selectionEnd;
    });

    ta.addEventListener('click', () => {
      activeCursorStart = ta.selectionStart;
      activeCursorEnd   = ta.selectionEnd;
    });
  });
}

/**
 * Insert `text` at the cursor position of `activeLessonTextarea`.
 * Returns false if no textarea is active.
 */
function insertAtCursor(text) {
  if (!activeLessonTextarea) return false;

  const ta    = activeLessonTextarea;
  const start = activeCursorStart ?? ta.value.length;
  const end   = activeCursorEnd   ?? ta.value.length;

  const before = ta.value.substring(0, start);
  const after  = ta.value.substring(end);

  ta.value = before + text + after;

  // Move the caret to just after the inserted text
  const newCursor = start + text.length;
  ta.selectionStart = newCursor;
  ta.selectionEnd   = newCursor;

  // Update tracked position
  activeCursorStart = newCursor;
  activeCursorEnd   = newCursor;

  // Give focus back so the user can keep typing
  ta.focus();

  return true;
}


/* ----------------------------------------------------------
   2. LESSON FORMSET — add / delete
   ---------------------------------------------------------- */

function initFormset() {
  const addBtn      = document.getElementById('add-lesson');
  const container   = document.getElementById('lessons-container');
  const template    = document.getElementById('lesson-template');
  const totalForms  = document.getElementById('id_lessons-TOTAL_FORMS');

  if (!addBtn || !container || !template || !totalForms) return;

  // Add lesson
  addBtn.addEventListener('click', () => {
    const count = parseInt(totalForms.value);
    const clone = template.content.cloneNode(true);
    const card  = clone.querySelector('.lesson-form');

    card.innerHTML = card.innerHTML.replace(/__prefix__/g, count);

    const orderInput = card.querySelector('input[name$="-order"]');
    if (orderInput) orderInput.value = count + 1;

    container.appendChild(card);
    totalForms.value = count + 1;

    // Track textareas inside the new card
    bindTextareaTracking(card);
  });

  // Delete lesson — event delegation covers dynamic cards too
  container.addEventListener('click', e => {
    const btn = e.target.closest('.delete-lesson-btn');
    if (!btn) return;

    const card           = btn.closest('.lesson-form');
    const deleteCheckbox = card.querySelector('input[type="checkbox"][name$="-DELETE"]');

    if (deleteCheckbox) {
      // Existing lesson: mark for deletion and hide
      deleteCheckbox.checked = true;
      card.style.display = 'none';

      // Clear tracking if the deleted card's textarea was active
      if (card.contains(activeLessonTextarea)) {
        activeLessonTextarea = null;
        activeCursorStart    = null;
        activeCursorEnd      = null;
      }
    } else {
      // New lesson: remove from DOM and fix TOTAL_FORMS
      if (card.contains(activeLessonTextarea)) {
        activeLessonTextarea = null;
        activeCursorStart    = null;
        activeCursorEnd      = null;
      }
      card.remove();
      totalForms.value = parseInt(totalForms.value) - 1;
    }
  });
}


/* ----------------------------------------------------------
   3. IMAGE UPLOAD / LIST / DELETE
   ---------------------------------------------------------- */

function buildImageCard(url, courseId, csrfToken) {
  const filename = url.split('/').pop();
  const origin   = window.location.origin;

  const div = document.createElement('div');
  div.className = 'p-3 bg-base-100 border rounded font-mono text-xs';

  div.innerHTML = `
    <img src="${url}" class="w-32 h-32 object-cover mb-2 rounded" alt="${filename}" />
    <div class="break-all mb-2">${origin}${url}</div>
    <div class="flex gap-2 mt-2 flex-wrap">
      <button class="btn btn-xs btn-outline insert-btn">insert at lesson cursor</button>
      <button class="btn btn-xs btn-outline copy-btn">copy</button>
      <button class="btn btn-xs btn-error delete-btn">delete</button>
    </div>
  `;

  const fullUrl = `${origin}${url}`;

  // Insert at cursor
  div.querySelector('.insert-btn').addEventListener('click', () => {
    const markdown = `![image](${fullUrl})`;
    const inserted = insertAtCursor(markdown);
    if (!inserted) {
      // Visual feedback: briefly change button label
      const btn = div.querySelector('.insert-btn');
      const original = btn.textContent;
      btn.textContent = 'focus a lesson first';
      btn.classList.add('btn-warning');
      setTimeout(() => {
        btn.textContent = original;
        btn.classList.remove('btn-warning');
      }, 2000);
    }
  });

  // Copy URL
  div.querySelector('.copy-btn').addEventListener('click', () => {
    navigator.clipboard.writeText(fullUrl);
  });

  // Delete image
  div.querySelector('.delete-btn').addEventListener('click', async () => {
    await fetch(`/dashboard/editor/${courseId}/delete-image/`, {
      method : 'POST',
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
        'X-CSRFToken' : csrfToken,
      },
      body: `filename=${filename}`,
    });
    div.remove();
  });

  return div;
}

function initImageUpload(courseId, csrfToken) {
  const uploadForm = document.getElementById('image-upload-form');
  const imageList  = document.getElementById('image-list');

  if (!uploadForm || !imageList) return;

  uploadForm.addEventListener('submit', async e => {
    e.preventDefault();
    const formData = new FormData(uploadForm);

    const res  = await fetch(`/dashboard/editor/${courseId}/upload-image/`, {
      method : 'POST',
      body   : formData,
      headers: { 'X-CSRFToken': csrfToken },
    });
    const data = await res.json();

    data.urls.forEach(url => {
      imageList.appendChild(buildImageCard(url, courseId, csrfToken));
    });

    uploadForm.reset();
  });
}

async function loadImages(courseId, csrfToken) {
  if (!courseId || courseId === 'null') return;

  const imageList = document.getElementById('image-list');
  if (!imageList) return;

  const res  = await fetch(`/dashboard/editor/${courseId}/images/`);
  const data = await res.json();

  data.urls.forEach(url => {
    imageList.appendChild(buildImageCard(url, courseId, csrfToken));
  });
}


/* ----------------------------------------------------------
   4. BOOT
   ---------------------------------------------------------- */

document.addEventListener('DOMContentLoaded', () => {
  // These values are injected by the template into a small inline <script>
  // before this file is loaded (see editor.html).
  const courseId  = window.EDITOR_COURSE_ID  ?? 'null';
  const csrfToken = window.EDITOR_CSRF_TOKEN ?? '';

  bindTextareaTracking();   // track existing textareas
  initFormset();            // add/delete lessons
  initImageUpload(courseId, csrfToken);
  loadImages(courseId, csrfToken);
});