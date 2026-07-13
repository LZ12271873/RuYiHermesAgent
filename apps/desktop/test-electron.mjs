import { app, BrowserWindow } from 'electron';
console.log('SUCCESS: imported', typeof app, typeof BrowserWindow);
app.whenReady().then(() => {
  console.log('APP READY');
  app.quit();
});
