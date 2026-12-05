package br.com.phc.lobobrowser;
import android.app.Activity;
import android.app.AlertDialog;
import android.content.Intent;
import android.net.Uri;
import org.json.JSONArray;
import org.json.JSONObject;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import javax.net.ssl.HttpsURLConnection;
import java.util.regex.Pattern;
import java.util.regex.Matcher;

final class UpdateCenter {
    private static final String API="https://api.github.com/repos/PauloHenrique76/LOBO-Browser/releases?per_page=30";
    private static final String PORTAL="https://github.com/PauloHenrique76/LOBO-Browser/releases";
    private static final Pattern TAG=Pattern.compile("v([0-9]{1,4})\\.([0-9]{1,4})(?:\\.([0-9]{1,4}))?(-alpha)?");
    static long key(String tag){
        Matcher m=TAG.matcher(tag);
        if(!m.matches())return -1;
        long a=Long.parseLong(m.group(1)),b=Long.parseLong(m.group(2)),c=m.group(3)==null?0:Long.parseLong(m.group(3));
        return ((a*10000+b)*10000+c)*2+(m.group(4)==null?1:0);
    }
    static void check(Activity activity){
        new Thread(()->{
            String result;
            HttpsURLConnection conn=null;
            try{
                conn=(HttpsURLConnection)new URL(API).openConnection();
                conn.setInstanceFollowRedirects(false);
                conn.setConnectTimeout(15000);conn.setReadTimeout(15000);
                conn.setRequestProperty("User-Agent","LOBO-Browser/2.2");
                conn.setRequestProperty("Accept","application/vnd.github+json");
                if(conn.getResponseCode()!=200)throw new IllegalStateException();
                ByteArrayOutputStream bytes=new ByteArrayOutputStream();
                try(InputStream in=conn.getInputStream()){
                    byte[] buffer=new byte[8192];int n;
                    while((n=in.read(buffer))!=-1){if(bytes.size()+n>1048576)throw new IllegalStateException();bytes.write(buffer,0,n);}
                }
                JSONArray releases=new JSONArray(new String(bytes.toByteArray(),StandardCharsets.UTF_8));
                long best=key("v2.2-alpha");String newest=null;
                for(int i=0;i<releases.length();i++){
                    JSONObject row=releases.optJSONObject(i);
                    if(row==null||row.optBoolean("draft",true))continue;
                    String tag=row.optString("tag_name","");long k=key(tag);
                    if(k>best){best=k;newest=tag;}
                }
                result=newest==null?"Nenhuma versão mais recente encontrada.":"Nova versão encontrada: "+newest;
            }catch(Exception ex){result="Não foi possível consultar as versões oficiais. Nenhuma atualização foi instalada.";}
            finally{if(conn!=null)conn.disconnect();}
            final String message=result;
            activity.runOnUiThread(()->{
                if(activity.isFinishing()||activity.isDestroyed())return;
                new AlertDialog.Builder(activity).setTitle("PHC Update Center")
                    .setMessage(message+"\n\nConsulte o portal oficial. Instalação automática desativada; use somente pacotes com assinatura permanente verificada.")
                    .setNegativeButton("Fechar",null).setPositiveButton("Portal oficial",(d,w)->{
                        try{activity.startActivity(new Intent(Intent.ACTION_VIEW,Uri.parse(PORTAL)));}catch(Exception e){new AlertDialog.Builder(activity).setMessage(PORTAL).setPositiveButton("OK",null).show();}
                    }).show();
            });
        },"lobo-update-check").start();
    }
}
