import { Manager } from 'smooshpack';

// There are two ways of initializing a preview, you can give it either an
// iframe element or a selector of an element to create an iframe on.
const manager = new Manager(
  '#app',
  {
    files: {
      '/index.js': {
        code: `console.log(require('uuid'))`,
      },
      '/index.html': {
        code: `<p>Working</p>`,
      },
    },
    entry: '/index.js',
    dependencies: {
      uuid: 'latest',
    },
    showOpenInCodeSandbox: false
  } /* We support a third parameter for advanced options, you can find more info in the bottom */
);