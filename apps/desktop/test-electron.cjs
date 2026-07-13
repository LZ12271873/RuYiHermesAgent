const { app, BrowserWindow } = require('electron');
console.log('CJS SUCCESS: imported', typeof app, typeof BrowserWindow);
app.whenReady().then(() => {
  console.log('APP READY');
  app.quit();
});
