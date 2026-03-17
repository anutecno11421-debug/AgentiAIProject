import org.junit.jupiter.api.*;
import org.openqa.selenium.*;
import org.openqa.selenium.chrome.ChromeDriver;
import org.openqa.selenium.support.ui.*;
import java.time.Duration;

// Step Definitions for: Navigate to URL and Search for Oops Concepts in Videos
// URL: https://rameshsoft.com

public class StepDefinitions {
    WebDriver driver;

    @BeforeEach
    void setUp() {
        driver = new ChromeDriver();
        driver.manage().timeouts().implicitlyWait(Duration.ofSeconds(10));
        driver.get("https://rameshsoft.com");
    }

    @AfterEach
    void tearDown() { driver.quit(); }

    @Test
    void https___rameshsoft_com() {
        driver.get("https://rameshsoft.com");
    }

    @Test
    void videos_link() {
        driver.findElement(By.xpath("//*[contains(text(),\"videos link\")]")).click();
    }

    @Test
    void search_input_field() {
        driver.findElement(By.name("search input field")).sendKeys("oops concepts");
    }

    @Test
    void search_button() {
        driver.findElement(By.xpath("//*[contains(text(),\"search button\")]")).click();
    }

    @Test
    void search_results() {
        Assertions.assertTrue(driver.findElement(By.xpath("//*[contains(text(),\"search results\")]")).isDisplayed());
    }

}