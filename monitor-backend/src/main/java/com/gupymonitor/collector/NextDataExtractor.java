package com.gupymonitor.collector;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

import java.time.OffsetDateTime;
import java.util.Map;
import java.util.Optional;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

@Component
public class NextDataExtractor {

    private static final Logger log = LoggerFactory.getLogger(NextDataExtractor.class);
    private static final Pattern NEXT_DATA_PATTERN = Pattern.compile(
            "<script id=\"__NEXT_DATA__\" type=\"application/json\">(.*?)</script>",
            Pattern.DOTALL
    );
    private final ObjectMapper objectMapper;

    public NextDataExtractor(ObjectMapper objectMapper) {
        this.objectMapper = objectMapper;
    }

    public Optional<JobRawData> extract(String html) {
        Matcher matcher = NEXT_DATA_PATTERN.matcher(html);
        if (!matcher.find()) {
            log.warn("Could not find __NEXT_DATA__ in HTML");
            return Optional.empty();
        }

        try {
            JsonNode nextData = objectMapper.readTree(matcher.group(1));
            JsonNode jobNode = nextData.path("props").path("pageProps").path("job");
            if (jobNode.isMissingNode()) {
                log.warn("Could not find job in __NEXT_DATA__");
                return Optional.empty();
            }
            return Optional.of(normalizeJob(jobNode));
        } catch (Exception e) {
            log.error("Error parsing __NEXT_DATA__", e);
            return Optional.empty();
        }
    }

    @SuppressWarnings("unchecked")
    private JobRawData normalizeJob(JsonNode jobNode) {
        JobRawData data = new JobRawData();
        data.setId(jobNode.path("id").asInt());
        data.setName(jobNode.path("name").asText());
        data.setDescription(jobNode.path("description").asText(null));
        data.setUrl(jobNode.path("careerPage").path("url").asText(null));
        
        JsonNode careerPage = jobNode.path("careerPage");
        if (!careerPage.isMissingNode()) {
            data.setCompany(careerPage.path("name").asText(null));
        }

        data.setWorkplaceType(jobNode.path("workplaceType").asText(null));
        data.setCity(jobNode.path("address").path("city").asText(null));
        data.setState(jobNode.path("address").path("state").asText(null));
        data.setJobType(jobNode.path("type").asText(null));
        
        String publishedDateStr = jobNode.path("publishedDate").asText(null);
        if (publishedDateStr != null) {
            data.setPublishedDate(OffsetDateTime.parse(publishedDateStr));
        }
        String updatedAtStr = jobNode.path("updatedAt").asText(null);
        if (updatedAtStr != null) {
            data.setUpdatedAt(OffsetDateTime.parse(updatedAtStr));
        }

        try {
            data.setRawJson(objectMapper.convertValue(jobNode, Map.class));
        } catch (Exception e) {
            log.warn("Could not convert job to raw JSON", e);
        }
        return data;
    }

    public static class JobRawData {
        private Integer id;
        private String name;
        private String company;
        private String description;
        private String workplaceType;
        private String city;
        private String state;
        private String jobType;
        private OffsetDateTime publishedDate;
        private OffsetDateTime updatedAt;
        private String url;
        private Map<String, Object> rawJson;

        public Integer getId() {
            return id;
        }

        public void setId(Integer id) {
            this.id = id;
        }

        public String getName() {
            return name;
        }

        public void setName(String name) {
            this.name = name;
        }

        public String getCompany() {
            return company;
        }

        public void setCompany(String company) {
            this.company = company;
        }

        public String getDescription() {
            return description;
        }

        public void setDescription(String description) {
            this.description = description;
        }

        public String getWorkplaceType() {
            return workplaceType;
        }

        public void setWorkplaceType(String workplaceType) {
            this.workplaceType = workplaceType;
        }

        public String getCity() {
            return city;
        }

        public void setCity(String city) {
            this.city = city;
        }

        public String getState() {
            return state;
        }

        public void setState(String state) {
            this.state = state;
        }

        public String getJobType() {
            return jobType;
        }

        public void setJobType(String jobType) {
            this.jobType = jobType;
        }

        public OffsetDateTime getPublishedDate() {
            return publishedDate;
        }

        public void setPublishedDate(OffsetDateTime publishedDate) {
            this.publishedDate = publishedDate;
        }

        public OffsetDateTime getUpdatedAt() {
            return updatedAt;
        }

        public void setUpdatedAt(OffsetDateTime updatedAt) {
            this.updatedAt = updatedAt;
        }

        public String getUrl() {
            return url;
        }

        public void setUrl(String url) {
            this.url = url;
        }

        public Map<String, Object> getRawJson() {
            return rawJson;
        }

        public void setRawJson(Map<String, Object> rawJson) {
            this.rawJson = rawJson;
        }
    }
}
