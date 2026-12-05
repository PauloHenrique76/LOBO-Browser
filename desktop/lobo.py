"""LOBO Browser — desktop prototype using Qt WebEngine."""
import sys
import os
from pathlib import Path
from PySide6.QtCore import Qt, QUrl, QTimer, QTime
from PySide6.QtGui import QAction, QKeySequence, QDesktopServices
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkRequest, QNetworkReply
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
    QToolBar, QLineEdit, QTabWidget, QLabel, QMessageBox, QFileDialog, QProgressBar)
from PySide6.QtWebEngineCore import QWebEngineProfile, QWebEnginePage, QWebEngineSettings, QWebEngineUrlRequestInterceptor, QWebEngineUrlRequestInfo
from PySide6.QtWebEngineWidgets import QWebEngineView
from navigation import resolve_input
from adfilter import is_blocked
from homepage import HOME_HTML
from update_center import API as UPDATE_API, PORTAL as UPDATE_PORTAL, newer_release
VERSION = '2.2-alpha'
HOME = 'lobo-home'
STYLE = '''
QMainWindow, QWidget { background: #101815; color: #e0f0e7; font-size: 14px; }
QToolBar { background: #16241e; border: 0; spacing: 6px; padding: 7px; }
QToolButton { color: #d9eee0; padding: 7px; border: 0; border-radius: 5px; }
QToolButton:hover { background: #284638; } QToolButton:disabled { color: #708078; }
QLineEdit { background: #0b110e; color: #edf8f0; border: 1px solid #3b7454; border-radius: 8px; padding: 8px; }
QTabBar::tab { background: #192921; color: #b9d2c1; padding: 8px 14px; min-width: 80px; max-width: 220px; }
QTabBar::tab:selected { background: #2a503b; color: white; }
QTabWidget::pane { border: 0; } QStatusBar { background: #14211a; }
QProgressBar { background: #23342a; border: 0; height: 3px; } QProgressBar::chunk { background: #4be18b; }
QMenu { background: #192921; color: white; } QMenu::item:selected { background: #315e46; }
'''
class AdInterceptor(QWebEngineUrlRequestInterceptor):
    def __init__(self, profile):
        super().__init__(profile)
        self.enabled = True
    def interceptRequest(self, info):
        if self.enabled and info.resourceType() != QWebEngineUrlRequestInfo.ResourceType.ResourceTypeMainFrame and is_blocked(info.requestUrl().host()):
            info.block(True)
class PrivatePage(QWebEnginePage):
    def acceptNavigationRequest(self, url, navigation_type, is_main_frame):
        # Apply the same scheme policy to main pages and frames.
        scheme = url.scheme().lower()
        if scheme not in ('https', 'about', 'blob', 'data'):
            return False
        if scheme == 'https' and (not url.host() or url.userInfo()):
            return False
        return super().acceptNavigationRequest(url, navigation_type, is_main_frame)
class WebTab(QWebEngineView):
    def __init__(self, window):
        super().__init__()
        self.window = window
        page = PrivatePage(window.profile, self)
        self.setPage(page)
        page.certificateError.connect(lambda error: error.rejectCertificate())
        page.permissionRequested.connect(window.request_permission)
        settings = page.settings()
        A = QWebEngineSettings.WebAttribute
        settings.setUnknownUrlSchemePolicy(QWebEngineSettings.UnknownUrlSchemePolicy.DisallowUnknownUrlSchemes)
        settings.setAttribute(A.LocalContentCanAccessRemoteUrls, False)
        settings.setAttribute(A.LocalContentCanAccessFileUrls, False)
        settings.setAttribute(A.JavascriptCanAccessClipboard, False)
        settings.setAttribute(A.JavascriptCanPaste, False)
        settings.setAttribute(A.AllowRunningInsecureContent, False)
        settings.setAttribute(A.WebRTCPublicInterfacesOnly, True)
        settings.setAttribute(A.DnsPrefetchEnabled, False)
        settings.setAttribute(A.FullScreenSupportEnabled, True)
        settings.setAttribute(A.PluginsEnabled, False)
        settings.setAttribute(A.PdfViewerEnabled, True)
        page.fullScreenRequested.connect(window.fullscreen_request)
        self.loadProgress.connect(lambda n: window.update_progress(self, n))
        self.loadFinished.connect(lambda ok: window.finished(self, ok))
        self.titleChanged.connect(lambda title: window.update_title(self, title))
        self.urlChanged.connect(lambda url: window.update_url(self, url))
        self.iconChanged.connect(lambda icon: window.update_icon(self, icon))
    def createWindow(self, window_type):
        background = window_type == QWebEnginePage.WebWindowType.WebBrowserBackgroundTab
        return self.window.new_tab(activate=not background)
class Browser(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('LOBO Browser | Privado')
        self.resize(1250, 820)
        self.setStyleSheet(STYLE)
        self.profile = QWebEngineProfile(self)
        assert self.profile.isOffTheRecord()
        self.profile.setHttpCacheType(QWebEngineProfile.HttpCacheType.MemoryHttpCache)
        self.profile.setPersistentCookiesPolicy(QWebEngineProfile.PersistentCookiesPolicy.NoPersistentCookies)
        self.profile.setPersistentPermissionsPolicy(QWebEngineProfile.PersistentPermissionsPolicy.StoreInMemory)
        self.profile.downloadRequested.connect(self.download)
        self.block_third_party = True
        self.cookie_filter = lambda request: not (self.block_third_party and request.thirdParty)
        self.profile.cookieStore().setCookieFilter(self.cookie_filter)
        self.interceptor = AdInterceptor(self.profile)
        self.profile.setUrlRequestInterceptor(self.interceptor)
        self.downloads = {}
        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        self.tabs.setTabsClosable(True)
        self.tabs.setMovable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.tabs.currentChanged.connect(self.refresh)
        central = QWidget(); layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0); layout.setSpacing(0)
        self.progress = QProgressBar(); self.progress.setRange(0, 100)
        self.progress.setTextVisible(False); self.progress.setFixedHeight(3); self.progress.hide()
        layout.addWidget(self.progress); layout.addWidget(self.tabs)
        self.setCentralWidget(central)
        self.bar = QToolBar('Navegação'); self.bar.setMovable(False); self.addToolBar(self.bar)
        brand = QLabel('  LOBO  '); brand.setStyleSheet('color:#64ee9c;font-weight:bold;font-size:20px;')
        self.bar.addWidget(brand)
        clock = QLabel(); self.bar.addWidget(clock)
        self.clock_timer = QTimer(self); self.clock_timer.timeout.connect(lambda: clock.setText(QTime.currentTime().toString('HH:mm'))); self.clock_timer.start(1000); clock.setText(QTime.currentTime().toString('HH:mm'))
        self.back = self.action('←', lambda: self.current_call('back'), 'Alt+Left', 'Voltar')
        self.forward = self.action('→', lambda: self.current_call('forward'), 'Alt+Right', 'Avançar')
        self.action('↻', lambda: self.current_call('reload'), 'Ctrl+R', 'Recarregar')
        self.action('×', self.escape_or_stop, 'Esc', 'Interromper / sair da tela cheia')
        self.action('Início', lambda: self.navigate(HOME), 'Alt+Home')
        self.security = QLabel('  Privado  '); self.bar.addWidget(self.security)
        self.address = QLineEdit(); self.address.setPlaceholderText('Pesquisar ou digitar endereço HTTPS')
        self.address.returnPressed.connect(self.go); self.bar.addWidget(self.address)
        self.action('Ir', self.go)
        self.action('+', lambda: self.new_tab(HOME), 'Ctrl+T', 'Nova aba')
        self.action('F11', self.toggle_fullscreen, 'F11', 'Tela cheia')
        self.action('Fechar aba', self.close_current, 'Ctrl+W', toolbar=False)
        self.action('Endereço', self.focus_address, 'Ctrl+L', toolbar=False)
        menu = self.menuBar().addMenu('Privacidade e ferramentas')
        self.cookies_action = QAction('Bloquear cookies de terceiros', self, checkable=True)
        self.cookies_action.setChecked(True); self.cookies_action.toggled.connect(self.set_cookie_policy)
        menu.addAction(self.cookies_action)
        self.ads_action = QAction('Bloquear anúncios e rastreadores', self, checkable=True)
        self.ads_action.setChecked(True); self.ads_action.toggled.connect(self.set_ads_policy)
        menu.addAction(self.ads_action)
        self.update_manager = QNetworkAccessManager(self)
        self.update_manager.setTransferTimeout(15000)
        self.update_reply = None
        update_action = QAction('PHC Update Center', self); update_action.triggered.connect(self.check_updates); menu.addAction(update_action)
        for title, callback in [('Encerrar e limpar sessão', self.clear_session), ('Limpar cookies da sessão', self.clear_cookies), ('Salvar página em PDF', self.save_pdf),
                                ('Zoom +', lambda: self.zoom(.1)), ('Zoom −', lambda: self.zoom(-.1)),
                                ('Zoom padrão', lambda: self.zoom(0)), ('Sobre o LOBO', self.about)]:
            act = QAction(title, self); act.triggered.connect(callback); menu.addAction(act)
        self.statusBar().showMessage('Sessão privada • downloads são mantidos onde você escolher')
        self.new_tab(None if '--smoke-test' in sys.argv else HOME)
    def action(self, text, callback, shortcut=None, tip=None, toolbar=True):
        act = QAction(text, self); act.triggered.connect(callback)
        if shortcut: act.setShortcut(QKeySequence(shortcut))
        if tip: act.setToolTip(tip)
        self.addAction(act)
        if toolbar: self.bar.addAction(act)
        return act
    def current(self): return self.tabs.currentWidget()
    def current_call(self, method):
        if self.current(): getattr(self.current(), method)()
    def new_tab(self, url=None, activate=True):
        view = WebTab(self); index = self.tabs.addTab(view, 'Nova aba')
        if activate: self.tabs.setCurrentIndex(index)
        if url == HOME: view.setHtml(HOME_HTML)
        elif url: view.setUrl(QUrl(url))
        return view
    def close_tab(self, index):
        view = self.tabs.widget(index)
        if view is None: return
        self.tabs.removeTab(index); view.stop(); view.deleteLater()
        if self.tabs.count() == 0: self.new_tab(HOME)
    def close_current(self): self.close_tab(self.tabs.currentIndex())
    def focus_address(self): self.address.setFocus(); self.address.selectAll()
    def go(self):
        try:
            url = resolve_input(self.address.text())
            if url: self.navigate(url)
        except ValueError as error: QMessageBox.warning(self, 'Endereço inválido', str(error))
    def navigate(self, url):
        if self.current():
            if url == HOME: self.current().setHtml(HOME_HTML)
            else: self.current().setUrl(QUrl(url))
    def update_title(self, view, title):
        i = self.tabs.indexOf(view)
        if i >= 0: self.tabs.setTabText(i, (title or 'Nova aba')[:35]); self.tabs.setTabToolTip(i, title)
    def update_icon(self, view, icon):
        i = self.tabs.indexOf(view)
        if i >= 0: self.tabs.setTabIcon(i, icon)
    def update_url(self, view, url):
        if view == self.current(): self.refresh()
    def refresh(self, *_):
        view = self.current()
        if not view or not hasattr(self, 'address'): return
        url = view.url(); self.address.setText('' if url.scheme() == 'data' else url.toString())
        scheme = url.scheme().lower()
        self.security.setText('  HTTPS  ' if scheme == 'https' else '  HTTP !  ' if scheme == 'http' else '  Privado  ')
        self.security.setStyleSheet('color:#f4be63;' if scheme == 'http' else 'color:#64ee9c;')
        self.security.setToolTip('HTTPS indica o esquema do endereço, não certifica a confiabilidade do site.')
        self.back.setEnabled(view.history().canGoBack()); self.forward.setEnabled(view.history().canGoForward())
        self.progress.hide()
    def update_progress(self, view, n):
        if view == self.current(): self.progress.setValue(n); self.progress.setVisible(n < 100)
    def finished(self, view, ok):
        if view == self.current():
            self.refresh()
            self.statusBar().showMessage('Página carregada • sessão privada' if ok else 'Falha ou carregamento interrompido; verifique endereço e conexão.', 5000)
    def request_permission(self, permission):
        origin = permission.securityOrigin().toString()
        feature = permission.permissionType().name
        answer = QMessageBox.question(self, 'Permissão do site', f'{origin}\n\nSolicita: {feature}\nPermitir nesta sessão?', QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No)
        if answer == QMessageBox.StandardButton.Yes: permission.grant()
        else: permission.deny()
    def set_cookie_policy(self, enabled):
        self.block_third_party = enabled
        self.statusBar().showMessage('Política alterada. Recarregue a página; cookies já existentes não são apagados.', 6000)
    def set_ads_policy(self, enabled):
        self.interceptor.enabled = enabled
        self.statusBar().showMessage('Filtro de anúncios alterado; recarregue a página.', 5000)
    def clear_session(self):
        if QMessageBox.question(self, 'Encerrar sessão', 'Fechar todas as abas e iniciar uma nova sessão privada? Downloads em andamento serão cancelados.', QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No) != QMessageBox.StandardButton.Yes:
            return
        for request in list(self.downloads.values()): request.cancel()
        old_profile = self.profile
        while self.tabs.count():
            view = self.tabs.widget(0); self.tabs.removeTab(0); view.stop(); view.deleteLater()
        old_profile.cookieStore().deleteAllCookies(); old_profile.clearHttpCache()
        self.profile = QWebEngineProfile(self)
        self.profile.setHttpCacheType(QWebEngineProfile.HttpCacheType.MemoryHttpCache)
        self.profile.setPersistentCookiesPolicy(QWebEngineProfile.PersistentCookiesPolicy.NoPersistentCookies)
        self.profile.setPersistentPermissionsPolicy(QWebEngineProfile.PersistentPermissionsPolicy.StoreInMemory)
        self.profile.cookieStore().setCookieFilter(self.cookie_filter)
        self.profile.downloadRequested.connect(self.download)
        self.interceptor = AdInterceptor(self.profile)
        self.interceptor.enabled = self.ads_action.isChecked()
        self.profile.setUrlRequestInterceptor(self.interceptor)
        self.new_tab(HOME)
        QTimer.singleShot(0, old_profile.deleteLater)
        self.statusBar().showMessage('Nova sessão privada iniciada.', 5000)
    def clear_cookies(self):
        self.profile.cookieStore().deleteAllCookies(); self.profile.clearHttpCache()
        self.statusBar().showMessage('Limpeza de cookies e cache solicitada. Feche o navegador para encerrar toda a sessão.', 7000)
    def download(self, request):
        suggested = Path(request.suggestedFileName() or 'download').name
        dest, _ = QFileDialog.getSaveFileName(self, 'Salvar download (arquivo permanece no disco)', str(Path.home() / 'Downloads' / suggested))
        if not dest: request.cancel(); return
        path = Path(dest); request.setDownloadDirectory(str(path.parent)); request.setDownloadFileName(path.name)
        key = request.id(); self.downloads[key] = request
        request.receivedBytesChanged.connect(lambda: self.download_progress(request))
        request.isFinishedChanged.connect(lambda: self.download_finished(key))
        request.accept()
    def download_progress(self, request):
        total = request.totalBytes(); received = request.receivedBytes()
        status = f'Download: {int(received * 100 / total)}%' if total > 0 else f'Download: {received} bytes'
        self.statusBar().showMessage(status)
    def download_finished(self, key):
        req = self.downloads.get(key)
        if req and req.isFinished():
            self.statusBar().showMessage(f'Download: {req.state().name}', 8000); self.downloads.pop(key, None)
    def save_pdf(self):
        if not self.current(): return
        filename, _ = QFileDialog.getSaveFileName(self, 'Salvar PDF', 'pagina.pdf', 'PDF (*.pdf)')
        if filename:
            if not filename.lower().endswith('.pdf'): filename += '.pdf'
            self.current().page().printToPdf(filename)
    def zoom(self, delta):
        if self.current(): self.current().setZoomFactor(max(.5, min(3, self.current().zoomFactor() + delta)) if delta else 1.)
    def escape_or_stop(self):
        if self.isFullScreen(): self.toggle_fullscreen()
        else: self.current_call('stop')
    def toggle_fullscreen(self):
        if self.isFullScreen(): self.showNormal(); self.bar.show(); self.menuBar().show(); self.tabs.tabBar().show()
        else: self.showFullScreen(); self.bar.hide(); self.menuBar().hide(); self.tabs.tabBar().hide(); self.statusBar().showMessage('Tela cheia: pressione Esc ou F11 para sair.', 8000)
    def fullscreen_request(self, request):
        request.accept()
        if request.toggleOn() != self.isFullScreen(): self.toggle_fullscreen()
    def check_updates(self):
        if self.update_reply is not None:
            return
        request = QNetworkRequest(QUrl(UPDATE_API))
        request.setRawHeader(b'User-Agent', b'LOBO-Browser/2.2')
        request.setRawHeader(b'Accept', b'application/vnd.github+json')
        request.setAttribute(QNetworkRequest.Attribute.RedirectPolicyAttribute, QNetworkRequest.RedirectPolicy.ManualRedirectPolicy)
        self.update_reply = self.update_manager.get(request)
        self.update_reply.finished.connect(self.update_finished)
        self.statusBar().showMessage('Consultando PHC Update Center...')
    def update_finished(self):
        reply = self.update_reply
        self.update_reply = None
        try:
            if reply.error() != QNetworkReply.NetworkError.NoError or reply.attribute(QNetworkRequest.Attribute.HttpStatusCodeAttribute) != 200:
                raise ValueError('Servidor indisponivel')
            tag = newer_release(bytes(reply.readAll()), VERSION)
        except (ValueError, TypeError):
            QMessageBox.warning(self, 'PHC Update Center', 'Não foi possível consultar as versões oficiais. Nenhuma atualização foi instalada.')
            return
        finally:
            reply.deleteLater()
        message = ('Nova versão encontrada: '+tag) if tag else 'Nenhuma versão mais recente encontrada.'
        message += '\n\nO portal permite consultar os arquivos. Não há instalação automática. Use somente pacotes com assinatura permanente verificada.'
        if QMessageBox.question(self, 'PHC Update Center', message+'\nAbrir o portal oficial?', QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No) == QMessageBox.StandardButton.Yes:
            QDesktopServices.openUrl(QUrl(UPDATE_PORTAL))
    def about(self):
        QMessageBox.information(self, 'Sobre', f'LOBO Browser {VERSION}\nProjeto PHC Especialistas Soft\nMotor Qt WebEngine / Chromium\nPerfil privado em memória. Não é VPN, antivírus ou garantia de anonimato.')
    def closeEvent(self, event):
        if self.downloads and QMessageBox.question(self, 'Downloads em andamento', 'Encerrar e cancelar os downloads?', QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No) != QMessageBox.StandardButton.Yes:
            event.ignore(); return
        for req in list(self.downloads.values()): req.cancel()
        for i in range(self.tabs.count()): self.tabs.widget(i).stop()
        event.accept()
def main():
    flags = os.environ.get('QTWEBENGINE_CHROMIUM_FLAGS', '')
    if os.environ.get('QTWEBENGINE_REMOTE_DEBUGGING') or os.environ.get('QTWEBENGINE_DISABLE_SANDBOX') not in (None, '', '0') or any(x in flags for x in ('--no-sandbox', '--disable-setuid-sandbox', '--disable-web-security', '--ignore-certificate-errors', '--remote-debugging')):
        raise SystemExit('Configuração insegura do motor. Remova as variáveis de ambiente inseguras.')
    app = QApplication(sys.argv); app.setApplicationName('LOBO Browser'); app.setOrganizationName('PHC Especialistas Soft')
    window = Browser(); window.show()
    if '--smoke-test' in sys.argv:
        assert window.profile.isOffTheRecord() and window.tabs.count() == 1
        view = window.new_tab(); assert window.tabs.count() == 2
        def done(ok):
            app.exit(0 if ok and view.title() == 'LOBO smoke' else 2)
        view.loadFinished.connect(done); view.setHtml('<html><title>LOBO smoke</title><body>OK</body></html>'); QTimer.singleShot(15000, lambda: app.exit(3))
    result = app.exec()
    for i in range(window.tabs.count()): window.tabs.widget(i).page().deleteLater()
    from PySide6.QtCore import QCoreApplication, QEvent
    QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    return result
if __name__ == '__main__': sys.exit(main())
