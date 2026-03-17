import org.junit.jupiter.api.*;
import org.openqa.selenium.*;
import org.openqa.selenium.chrome.ChromeDriver;
import org.openqa.selenium.support.ui.*;
import java.time.Duration;

// Step Definitions for: Navigate to URL and Click on Blog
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
    void Blog_link() {
        driver.findElement(By.xpath("//*[contains(text(),\"Blog link\")]")).click();
    }

    @Test
    void Blog_page_title() {
        Assertions.assertTrue(driver.findElement(By.xpath("//*[contains(text(),\"Blog page title\")]")).isDisplayed());
    }

}