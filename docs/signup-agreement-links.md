# Signup agreement URLs

DEV and PROD app builds share the GitHub Pages origin. Pages publishes the root of `main` after merge. A branch or pull request is only a source preview. To preview locally, serve the repository root and use the same paths starting at `/html/`.

| Document | DEV and PROD English | DEV and PROD Korean |
| --- | --- | --- |
| Signup Service Terms | [EN](https://diveroid-software.github.io/diveroid-app-cs-pages/html/signup-service-terms.html?lang=en) | [KO](https://diveroid-software.github.io/diveroid-app-cs-pages/html/signup-service-terms.html?lang=ko) |
| Signup Privacy Notice | [EN](https://diveroid-software.github.io/diveroid-app-cs-pages/html/signup-privacy-notice.html?lang=en) | [KO](https://diveroid-software.github.io/diveroid-app-cs-pages/html/signup-privacy-notice.html?lang=ko) |

The WebView supplies `lang=ko` for Korean and `lang=en` for other app languages. Both routes also accept the existing `setLang` bridge event. Direct visitors without a supported query value receive Korean if the browser language is Korean and English otherwise.

## Release gate

AUTH-TERMS-DOC-001 covers the app `signup` event and the `account-signup` and `privacy-roles` documents. The current review state is unreviewed for customer display, including Korean and English. Both routes show an unavailable message. Their HTTP status only indicates whether the page loaded.

Before wiring signup to these routes in either app environment, obtain Jay’s approval for the document text, version, effective date, operating entity and applicable markets and languages. Publish the approved documents and verify both live URLs in the signup WebView before enabling any consent that depends on them.

The existing My Page and billing destinations are `/html/terms-of-use.html` for purchase, refund and warranty and `/html/privacy-policy.html` for the CS privacy policy.

## Mobile preview

[English signup service terms](images/signup-service-terms-en.png) · [Korean signup privacy notice](images/signup-privacy-notice-ko.png)
