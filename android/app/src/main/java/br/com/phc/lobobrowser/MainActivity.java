package br.com.phc.lobobrowser;

import android.app.Activity;
import android.app.AlertDialog;
import android.os.Bundle;
import android.graphics.Color;
import android.net.Uri;
import android.net.http.SslError;
import android.view.View;
import android.view.WindowInsets;
import android.view.inputmethod.EditorInfo;
import android.view.inputmethod.InputMethodManager;
import android.content.Context;
import android.webkit.*;
import android.widget.*;
import java.net.URI;
import java.util.Locale;

public class MainActivity extends Activity {
    private static final int BG = Color.rgb(16,24,21), GREEN = Color.rgb(85,230,144);
    private WebView web;
    private LinearLayout root;
    private EditText address;
    private TextView status;
    private static final String SEARCH = "https://duckduckgo.com/";
    private LinearLayout home;
    private volatile boolean blockAds = true;
    private boolean closing = false, clearing = false, resetHistory = false, mainFrameFailed = false;
    private LinearLayout toolbar;
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().addFlags(android.view.WindowManager.LayoutParams.FLAG_SECURE);
        root = new LinearLayout(this); root.setImportantForAutofill(View.IMPORTANT_FOR_AUTOFILL_NO_EXCLUDE_DESCENDANTS); root.setOrientation(LinearLayout.VERTICAL); root.setBackgroundColor(BG);
        if (android.os.Build.VERSION.SDK_INT >= 35) {
            root.setOnApplyWindowInsetsListener((v,i)-> { android.graphics.Insets bars=i.getInsets(WindowInsets.Type.systemBars()); v.setPadding(bars.left,bars.top,bars.right,bars.bottom); return i; });
        }
        TextView brand = new TextView(this); brand.setText("LOBO BROWSER  •  PHC Especialistas Soft"); brand.setTextColor(GREEN); brand.setTextSize(16); brand.setPadding(12,12,12,6); root.addView(brand);
        address = new EditText(this); address.setSingleLine(); address.setTextColor(Color.WHITE); address.setHintTextColor(0xffb6c9bf); address.setHint("Pesquisar ou digitar endereço HTTPS"); address.setImeOptions(EditorInfo.IME_ACTION_GO | EditorInfo.IME_FLAG_NO_PERSONALIZED_LEARNING); address.setSaveEnabled(false); root.addView(address);
        LinearLayout bar = new LinearLayout(this); toolbar = bar; root.addView(bar);
        addButton(bar,"←",()->{if(web.canGoBack())web.goBack();}); addButton(bar,"→",()->{if(web.canGoForward())web.goForward();}); addButton(bar,"↻",()->web.reload()); addButton(bar,"Início",()->clearSession(false)); addButton(bar,"Ads",()->{blockAds=!blockAds;status.setText(blockAds?"Filtro de anúncios ligado":"Filtro de anúncios desligado");if(web.getVisibility()==View.VISIBLE)web.reload();}); addButton(bar,"Limpar",()->new AlertDialog.Builder(this).setTitle("Limpar sessão?").setMessage("Fecha a página e solicita a limpeza de cookies e dados de sites deste aplicativo.").setNegativeButton("Cancelar",null).setPositiveButton("Limpar",(d,w)->clearSession(false)).show());
        status = new TextView(this); status.setTextColor(GREEN); status.setPadding(12,4,12,4); status.setText("HTTPS obrigatório • sessão temporária experimental"); root.addView(status);
        home = new LinearLayout(this); home.setOrientation(LinearLayout.VERTICAL); home.setGravity(android.view.Gravity.CENTER); home.setPadding(24,12,24,12);
        ImageView logo = new ImageView(this); logo.setImageResource(br.com.phc.lobobrowser.R.drawable.lobo); int logoSize=(int)(112*getResources().getDisplayMetrics().density); home.addView(logo,new LinearLayout.LayoutParams(logoSize,logoSize));
        TextView title = new TextView(this); title.setText("LOBO BROWSER 2.2"); title.setTextColor(GREEN); title.setTextSize(24); title.setGravity(android.view.Gravity.CENTER); home.addView(title);
        TextClock clock = new TextClock(this); clock.setFormat12Hour("HH:mm"); clock.setFormat24Hour("HH:mm"); clock.setTextColor(GREEN); clock.setTextSize(28); home.addView(clock);
        TextView info = new TextView(this); info.setText("Página inicial local • sem anúncios\nPesquise na barra acima e pressione Ir.\nFiltro de anúncios e rastreadores experimental.\nInício / Limpar encerra a sessão local.\n\nPaulo Henrique Cardoso\nPHC Especialistas Soft"); info.setTextColor(0xffdceee3); info.setGravity(android.view.Gravity.CENTER); info.setTextSize(14); home.addView(info);
        Button search = new Button(this); search.setText("Pesquisar / acessar site"); search.setOnClickListener(v->{address.requestFocus();((InputMethodManager)getSystemService(Context.INPUT_METHOD_SERVICE)).showSoftInput(address,InputMethodManager.SHOW_IMPLICIT);}); home.addView(search);
        Button update = new Button(this); update.setText("PHC Update Center"); update.setOnClickListener(v->UpdateCenter.check(this)); home.addView(update);
        root.addView(home,new LinearLayout.LayoutParams(-1,0,1));
        setContentView(root);
        address.setOnEditorActionListener((v,action,event)->{if(action==EditorInfo.IME_ACTION_GO){navigate();return true;}return false;});
        clearSession(false);
    }
    private void createWebView(){
        web = new WebView(this); web.setSaveEnabled(false); web.setVisibility(View.GONE); root.addView(web,new LinearLayout.LayoutParams(-1,0,1));
        WebView.setWebContentsDebuggingEnabled(false);
        WebSettings s=web.getSettings(); s.setJavaScriptEnabled(true); s.setDomStorageEnabled(true); s.setAllowFileAccess(false); s.setAllowContentAccess(false); s.setAllowFileAccessFromFileURLs(false); s.setAllowUniversalAccessFromFileURLs(false); s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW); s.setCacheMode(WebSettings.LOAD_NO_CACHE); s.setSaveFormData(false); s.setSupportMultipleWindows(false); s.setJavaScriptCanOpenWindowsAutomatically(false); s.setSafeBrowsingEnabled(true); s.setMediaPlaybackRequiresUserGesture(true);
        CookieManager cookies=CookieManager.getInstance(); cookies.setAcceptCookie(true); cookies.setAcceptThirdPartyCookies(web,false);
        web.setWebViewClient(new WebViewClient(){
            @Override public WebResourceResponse shouldInterceptRequest(WebView v,WebResourceRequest r){
                if(blockAds && !r.isForMainFrame() && AdFilter.isBlocked(r.getUrl().getHost()))
                    return new WebResourceResponse("text/plain","UTF-8",new java.io.ByteArrayInputStream(new byte[0]));
                return null;
            }
            @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r){
                Uri target=r.getUrl();
                if(!"https".equalsIgnoreCase(target.getScheme()) || target.getHost()==null || target.getUserInfo()!=null){
                    if(r.isForMainFrame())status.setText("Endereço bloqueado: HTTPS válido sem credenciais embutidas");
                    return true;
                }
                return false;
            }
            @Override public void onSafeBrowsingHit(WebView v,WebResourceRequest r,int threatType,SafeBrowsingResponse response){
                if(android.os.Build.VERSION.SDK_INT >= 27){
                    response.backToSafety(true);
                }else{
                    v.stopLoading();
                }
                if(r.isForMainFrame()){mainFrameFailed=true;status.setText("Página bloqueada pelo Safe Browsing");}
            }
            @Override public void onReceivedSslError(WebView v,SslErrorHandler h,SslError e){h.cancel();mainFrameFailed=true;status.setText("Conexão bloqueada: certificado inválido");}
            @Override public void onPageStarted(WebView v,String url,android.graphics.Bitmap icon){if(clearing || closing)return;mainFrameFailed=false;address.setText(url);status.setText("Carregando • HTTPS");}
            @Override public void onPageFinished(WebView v,String url){if(closing || clearing)return;if(resetHistory){v.clearHistory();resetHistory=false;}if(!mainFrameFailed && url.startsWith("https://"))status.setText("Sessão temporária experimental • HTTPS");}
            @Override public void onReceivedError(WebView v,WebResourceRequest r,WebResourceError e){if(r.isForMainFrame()){mainFrameFailed=true;status.setText("Falha ao carregar a página");}}
            @Override public void onReceivedHttpError(WebView v,WebResourceRequest r,WebResourceResponse response){if(r.isForMainFrame()){mainFrameFailed=true;status.setText("Erro HTTP: "+response.getStatusCode());}}
        });
        web.setWebChromeClient(new WebChromeClient(){
            @Override public void onPermissionRequest(PermissionRequest r){r.deny();}
            @Override public void onGeolocationPermissionsShowPrompt(String o,GeolocationPermissions.Callback c){c.invoke(o,false,false);}
            @Override public boolean onShowFileChooser(WebView v,ValueCallback<Uri[]> callback,FileChooserParams params){callback.onReceiveValue(null);return true;}
        });
        web.setDownloadListener((url,ua,disposition,mime,len)->status.setText("Downloads desativados nesta versão de teste"));
    }
    private void addButton(LinearLayout bar,String label,Runnable action){Button b=new Button(this);b.setText(label);b.setTextColor(GREEN);b.setTextSize(12);b.setMinWidth(0);b.setMinimumWidth(0);b.setPadding(0,0,0,0);bar.addView(b,new LinearLayout.LayoutParams(0,-2,1));b.setOnClickListener(v->{if(!clearing && !closing)action.run();});}
    private void navigate(){if(clearing || closing)return;String t=address.getText().toString().trim();if(t.isEmpty())return;String lower=t.toLowerCase(Locale.ROOT);String dest;
        if(lower.startsWith("https://")){dest=t;}
        else if(lower.contains("://")||lower.matches("^(javascript|data|file|intent|content|about):.*")){status.setText("Esquema não permitido");return;}
        else if(!t.matches(".*\\s.*") && t.contains(".")){dest="https://"+t;}
        else {dest=SEARCH+"?q="+Uri.encode(t);}
        try{URI u=new URI(dest);if(u.getHost()==null||u.getUserInfo()!=null||!"https".equalsIgnoreCase(u.getScheme()))throw new Exception();}catch(Exception e){status.setText("Endereço inválido");return;}
        ((InputMethodManager)getSystemService(Context.INPUT_METHOD_SERVICE)).hideSoftInputFromWindow(address.getWindowToken(),0);home.setVisibility(View.GONE);web.setVisibility(View.VISIBLE);web.loadUrl(dest);
    }
    private void clearSession(boolean exit){
        if(clearing || closing)return;
        clearing=true;closing=exit;
        address.setEnabled(false); address.setText("");
        status.setText("Limpando dados da sessão…");
        destroyWebView();
        WebStorage.getInstance().deleteAllData();GeolocationPermissions.getInstance().clearAll();
        WebViewDatabase.getInstance(this).clearHttpAuthUsernamePassword();
        CookieManager.getInstance().removeAllCookies(ok->{
            CookieManager.getInstance().flush();
            if(isFinishing() || isDestroyed())return;
            if(exit){finish();return;}
            createWebView(); clearing=false;resetHistory=true;address.setEnabled(true);home.setVisibility(View.VISIBLE);status.setText("Início local • sessão temporária • filtro "+(blockAds?"ligado":"desligado"));
        });
    }
    @Override public void onBackPressed(){if(clearing || closing)return;if(web.getVisibility()==View.VISIBLE){if(web.canGoBack())web.goBack();else clearSession(false);return;}new AlertDialog.Builder(this).setTitle("Sair e limpar sessão?").setNegativeButton("Cancelar",null).setPositiveButton("Sair",(d,w)->{clearSession(true);}).show();}
    private void destroyWebView(){
        if(web==null)return;
        WebView old=web; web=null;
        old.stopLoading(); old.clearHistory(); old.clearCache(true); old.clearFormData(); old.clearSslPreferences();
        root.removeView(old); old.destroy();
    }
    @Override protected void onDestroy(){
        closing=true; destroyWebView(); WebStorage.getInstance().deleteAllData();
        GeolocationPermissions.getInstance().clearAll(); WebViewDatabase.getInstance(this).clearHttpAuthUsernamePassword();
        CookieManager.getInstance().removeAllCookies(removed->CookieManager.getInstance().flush());
        super.onDestroy();
    }
}
