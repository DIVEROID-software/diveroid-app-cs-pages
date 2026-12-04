var signupDocumentTitle = document.getElementById("document-title");
var signupDocumentStatus = document.getElementById("document-status");
var signupTitleEn = signupDocumentTitle.textContent.trim();
var signupStatusEn = signupDocumentStatus.textContent;

function setSignupDocumentLang(lang) {
  if (lang !== "en" && lang !== "ko") return;

  var title = lang === "ko" ? signupDocumentTitle.dataset.titleKo : signupTitleEn;
  signupDocumentTitle.textContent = title;
  signupDocumentStatus.textContent =
    lang === "ko" ? "현재 이 문서를 확인할 수 없습니다." : signupStatusEn;
  document.querySelector(".btn-close").setAttribute("aria-label", lang === "ko" ? "닫기" : "Close");
  document.documentElement.lang = lang;
  document.title = title + " — DIVEROID";
}

onBridgeMessage("setLang", setSignupDocumentLang);
setSignupDocumentLang(initLang());
