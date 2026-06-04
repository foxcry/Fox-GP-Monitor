package com.gupymonitor.collector;

import com.gupymonitor.config.AppConfig;
import com.microsoft.playwright.BrowserContext;
import com.microsoft.playwright.ElementHandle;
import com.microsoft.playwright.Page;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

@Component
public class SearchCollector {

    private static final Logger log = LoggerFactory.getLogger(SearchCollector.class);
    private final BrowserManager browserManager;

    public SearchCollector(BrowserManager browserManager) {
        this.browserManager = browserManager;
    }

    public List<String> collectJobUrls(AppConfig config) {
        String url = buildUrl(config.getFilter());
        int maxPages = config.getMonitor().getMaxPages();
        Set<String> seen = new HashSet<>();
        List<String> ordered = new ArrayList<>();

        log.info("Starting search collection from: {}", url);

        try (BrowserContext context = browserManager.createContext()) {
            Page page = context.newPage();
            page.navigate(url, new Page.NavigateOptions().setWaitUntil(Page.WaitUntilState.DOMCONTENTLOADED));
            page.waitForSelector("a[href*=\"/job/\"]", new Page.WaitForSelectorOptions().setTimeout(15000));

            collectLinks(page, seen, ordered);

            for (int click = 0; click < maxPages; click++) {
                ElementHandle loadMoreBtn = page.querySelector("button:has-text('Carregar mais'), button:has-text('Ver mais')");
                if (loadMoreBtn == null) break;

                int beforeSize = ordered.size();
                loadMoreBtn.click(new ElementHandle.ClickOptions().setTimeout(5000));
                page.waitForTimeout(2000);
                collectLinks(page, seen, ordered);

                if (ordered.size() == beforeSize) break;
            }

            page.close();
        }

        log.info("Collected {} unique job URLs", ordered.size());
        return ordered;
    }

    private void collectLinks(Page page, Set<String> seen, List<String> ordered) {
        List<ElementHandle> links = page.querySelectorAll("a[href*=\"/job/\"]");
        for (ElementHandle link : links) {
            String href = link.getAttribute("href");
            if (href != null && !seen.contains(href)) {
                seen.add(href);
                ordered.add(href.startsWith("http") ? href : "https://portal.gupy.io" + href);
            }
        }
    }

    private String buildUrl(AppConfig.Filter filter) {
        StringBuilder url = new StringBuilder("https://portal.gupy.io/job-search?");
        
        if (filter.getSortBy() != null && !filter.getSortBy().isEmpty()) {
            url.append("sortBy=").append(filter.getSortBy()).append("&");
        }
        
        if (filter.getWorkplaceTypes() != null) {
            for (String type : filter.getWorkplaceTypes()) {
                url.append("workplaceTypes[]=").append(type).append("&");
            }
        }
        
        if (filter.getSearchTerm() != null && !filter.getSearchTerm().isEmpty()) {
            url.append("searchTerm=").append(filter.getSearchTerm()).append("&");
        }
        
        if (filter.getState() != null && !filter.getState().isEmpty()) {
            url.append("state=").append(filter.getState()).append("&");
        }
        
        if (filter.getCity() != null && !filter.getCity().isEmpty()) {
            url.append("city=").append(filter.getCity()).append("&");
        }

        return url.toString();
    }
}
