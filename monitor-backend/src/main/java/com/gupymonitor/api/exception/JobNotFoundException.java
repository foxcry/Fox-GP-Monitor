package com.gupymonitor.api.exception;

public class JobNotFoundException extends RuntimeException {
    public JobNotFoundException(Integer id) {
        super("Job not found: " + id);
    }
}
