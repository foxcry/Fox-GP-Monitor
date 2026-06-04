package com.gupymonitor.config;

import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.stereotype.Component;

import java.util.List;

@Component
@ConfigurationProperties(prefix = "app-config")
public class AppConfig {

    private String discordWebhookUrl;
    private String gupySessionCookie;
    private String corsOrigins;

    private Filter filter = new Filter();
    private Monitor monitor = new Monitor();
    private Notifications notifications = new Notifications();
    private Applications applications = new Applications();

    public static class Filter {
        private List<String> workplaceTypes = List.of("remote");
        private String sortBy = "publishedDate";
        private String searchTerm = "";
        private String state = "";
        private String city = "";

        public List<String> getWorkplaceTypes() {
            return workplaceTypes;
        }

        public void setWorkplaceTypes(List<String> workplaceTypes) {
            this.workplaceTypes = workplaceTypes;
        }

        public String getSortBy() {
            return sortBy;
        }

        public void setSortBy(String sortBy) {
            this.sortBy = sortBy;
        }

        public String getSearchTerm() {
            return searchTerm;
        }

        public void setSearchTerm(String searchTerm) {
            this.searchTerm = searchTerm;
        }

        public String getState() {
            return state;
        }

        public void setState(String state) {
            this.state = state;
        }

        public String getCity() {
            return city;
        }

        public void setCity(String city) {
            this.city = city;
        }
    }

    public static class Monitor {
        private int intervalMinutes = 30;
        private int maxPages = 5;

        public int getIntervalMinutes() {
            return intervalMinutes;
        }

        public void setIntervalMinutes(int intervalMinutes) {
            this.intervalMinutes = intervalMinutes;
        }

        public int getMaxPages() {
            return maxPages;
        }

        public void setMaxPages(int maxPages) {
            this.maxPages = maxPages;
        }
    }

    public static class Notifications {
        private boolean console = true;
        private boolean discord = false;

        public boolean isConsole() {
            return console;
        }

        public void setConsole(boolean console) {
            this.console = console;
        }

        public boolean isDiscord() {
            return discord;
        }

        public void setDiscord(boolean discord) {
            this.discord = discord;
        }
    }

    public static class Applications {
        private boolean sync = false;
        private int intervalMinutes = 60;

        public boolean isSync() {
            return sync;
        }

        public void setSync(boolean sync) {
            this.sync = sync;
        }

        public int getIntervalMinutes() {
            return intervalMinutes;
        }

        public void setIntervalMinutes(int intervalMinutes) {
            this.intervalMinutes = intervalMinutes;
        }
    }

    public String getDiscordWebhookUrl() {
        return discordWebhookUrl;
    }

    public void setDiscordWebhookUrl(String discordWebhookUrl) {
        this.discordWebhookUrl = discordWebhookUrl;
    }

    public String getGupySessionCookie() {
        return gupySessionCookie;
    }

    public void setGupySessionCookie(String gupySessionCookie) {
        this.gupySessionCookie = gupySessionCookie;
    }

    public String getCorsOrigins() {
        return corsOrigins;
    }

    public void setCorsOrigins(String corsOrigins) {
        this.corsOrigins = corsOrigins;
    }

    public Filter getFilter() {
        return filter;
    }

    public void setFilter(Filter filter) {
        this.filter = filter;
    }

    public Monitor getMonitor() {
        return monitor;
    }

    public void setMonitor(Monitor monitor) {
        this.monitor = monitor;
    }

    public Notifications getNotifications() {
        return notifications;
    }

    public void setNotifications(Notifications notifications) {
        this.notifications = notifications;
    }

    public Applications getApplications() {
        return applications;
    }

    public void setApplications(Applications applications) {
        this.applications = applications;
    }
}
