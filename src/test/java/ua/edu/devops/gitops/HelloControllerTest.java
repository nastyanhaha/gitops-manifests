package ua.edu.devops.gitops;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.web.servlet.MockMvc;

import static org.hamcrest.Matchers.containsString;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@SpringBootTest(properties = {"app.greeting=Hello, GitOps!", "app.release=1.0.0"})
@AutoConfigureMockMvc
class HelloControllerTest {
    @Autowired MockMvc mvc;

    @Test
    void returnsMessageAndRelease() throws Exception {
        mvc.perform(get("/api/message"))
            .andExpect(status().isOk())
            .andExpect(jsonPath("$.message").value("Hello, GitOps!"))
            .andExpect(jsonPath("$.release").value("1.0.0"));
    }

    @Test
    void rendersHomePage() throws Exception {
        mvc.perform(get("/")).andExpect(status().isOk())
            .andExpect(content().string(containsString("Hello, GitOps!")))
            .andExpect(content().string(containsString("GitOps Lab")));
    }

    @Test
    void reportsReadiness() throws Exception {
        mvc.perform(get("/actuator/health/readiness"))
            .andExpect(status().isOk())
            .andExpect(jsonPath("$.status").value("UP"));
    }
}
