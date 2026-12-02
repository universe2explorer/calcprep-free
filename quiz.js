
function checkAnswer(btn) {
  var q = btn.closest('.q');
  var correct = parseInt(q.getAttribute('data-correct'), 10);
  var radios = q.querySelectorAll('input[type=radio]');
  var fb = q.querySelector('.feedback');
  for (var i = 0; i < radios.length; i++) {
    if (radios[i].checked) {
      if (i === correct) { fb.textContent = 'Correct!'; fb.style.color = 'green'; }
      else { fb.textContent = 'Not quite — try again, or reveal the answer.'; fb.style.color = '#b00'; }
      return;
    }
  }
  fb.textContent = 'Pick an answer first.';
}
function revealAnswer(btn) {
  var q = btn.closest('.q');
  var a = q.querySelector('.answer');
  if (a) { a.style.display = (a.style.display === 'none' || a.style.display === '') ? 'block' : 'none'; }
}
