package br.com.phc.lobobrowser;

import java.util.Locale;
final class AdFilter {
    private static final String[] DOMAINS={"doubleclick.net","googlesyndication.com","googleadservices.com","adservice.google.com","adnxs.com","adsrvr.org","criteo.com","criteo.net","taboola.com","outbrain.com","rubiconproject.com","pubmatic.com","openx.net","scorecardresearch.com","quantserve.com","google-analytics.com","analytics.google.com","googletagmanager.com","demdex.net","mathtag.com","advertising.com","bidswitch.net","casalemedia.com","smartadserver.com","adform.net"};
    static boolean isBlocked(String host){
        if(host==null)return false;
        host=host.toLowerCase(Locale.ROOT);
        if(host.endsWith("."))host=host.substring(0,host.length()-1);
        for(String d:DOMAINS)if(host.equals(d)||host.endsWith("."+d))return true;
        return false;
    }
}
