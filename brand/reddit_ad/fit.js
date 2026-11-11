// Shrinks any element with data-fit="<px>" until its single line of text is no wider than that many pixels.
// The text is measured through an inline wrapper, so it works inside flex columns and rotated boxes.
document.querySelectorAll("[data-fit]").forEach((el) => {
  const max = Number(el.dataset.fit), span = document.createElement("span");
  span.style.display = "inline-block";
  while (el.firstChild) span.appendChild(el.firstChild);
  el.appendChild(span);
  const w = span.offsetWidth;
  if (w > max) el.style.fontSize = (parseFloat(getComputedStyle(el).fontSize) * max) / w + "px";
});
