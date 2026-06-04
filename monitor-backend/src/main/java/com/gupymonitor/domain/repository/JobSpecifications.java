package com.gupymonitor.domain.repository;

import com.gupymonitor.domain.model.Job;
import org.springframework.data.jpa.domain.Specification;

public class JobSpecifications {

    public static Specification<Job> searchByTerm(String term) {
        return (root, query, cb) -> {
            String pattern = "%" + term.toLowerCase() + "%";
            return cb.or(
                    cb.like(cb.lower(root.get("name")), pattern),
                    cb.like(cb.lower(root.get("company")), pattern)
            );
        };
    }

    public static Specification<Job> byStatus(boolean novas, boolean visualizadas, boolean inscritas) {
        Specification<Job> spec = Specification.where(null);

        if (novas) {
            spec = spec.and((root, q, cb) -> cb.isFalse(root.get("visualizada")));
        } else if (visualizadas) {
            spec = spec.and((root, q, cb) -> cb.isTrue(root.get("visualizada")));
        }

        if (inscritas) {
            spec = spec.and((root, q, cb) -> cb.isTrue(root.get("inscrito")));
        }

        return spec;
    }
}
