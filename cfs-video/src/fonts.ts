import {continueRender, delayRender, staticFile} from 'remotion';

const faces: Array<[string, string, string, string]> = [
  ['Montserrat', 'fonts/montserrat-latin-900-normal.woff2', '900', 'normal'],
  ['Montserrat', 'fonts/montserrat-latin-600-normal.woff2', '600', 'normal'],
  ['Playfair Display', 'fonts/playfair-display-latin-700-italic.woff2', '700', 'italic'],
];

if (typeof document !== 'undefined') {
  const handle = delayRender('Chargement des polices');
  Promise.all(
    faces.map(([family, file, weight, style]) =>
      new FontFace(family, `url(${staticFile(file)}) format('woff2')`, {weight, style})
        .load()
        .then((f) => document.fonts.add(f)),
    ),
  )
    .then(() => continueRender(handle))
    .catch((e) => {
      console.error(e);
      continueRender(handle);
    });
}
