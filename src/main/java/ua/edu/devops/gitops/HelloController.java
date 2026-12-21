package ua.edu.devops.gitops;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class HelloController {
    private final String greeting;
    private final String release;

    public HelloController(@Value("${app.greeting}") String greeting,
                           @Value("${app.release}") String release) {
        this.greeting = greeting;
        this.release = release;
    }

    public record Message(String message, String release) {}

    @GetMapping("/api/message")
    public Message message() {
        return new Message(greeting, release);
    }

    @GetMapping(value = "/", produces = MediaType.TEXT_HTML_VALUE + ";charset=UTF-8")
    public String home() {
        return """
            <!doctype html>
            <html lang="en"><head><meta charset="utf-8">
            <meta name="viewport" content="width=device-width, initial-scale=1">
            <title>GitOps Lab</title>
            <style>
            body{margin:0;background:#101828;color:#f2f4f7;font:18px system-ui,sans-serif}
            main{max-width:680px;margin:12vh auto;padding:36px;border:1px solid #344054;border-radius:18px}
            small{color:#84caff;letter-spacing:.12em;text-transform:uppercase}
            h1{font-size:clamp(32px,6vw,56px);margin:18px 0}
            p{color:#d0d5dd} a{color:#84caff}
            </style></head><body><main>
            <small>GitOps Lab / Spring Boot</small><h1>%s</h1>
            <p>Release <strong>%s</strong></p><a href="/api/message">View JSON response</a>
            </main></body></html>
            """.formatted(escape(greeting), escape(release));
    }

    private static String escape(String value) {
        return value.replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace("\"", "&quot;").replace("'", "&#39;");
    }
}
