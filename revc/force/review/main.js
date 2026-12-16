try {
  punches();
  matrix();
  geometry();
  reorientation();
  activeBalance();
  smallerChanges();
  compareDesign();
  protection();
  costs();
  measured();
  evidenceLinks();
  startReplays();
  document.body.dataset.ready="true";
} catch(err) {
  message(err);
  throw err;
}
// LOCAL_BROWSER_CHECKS
