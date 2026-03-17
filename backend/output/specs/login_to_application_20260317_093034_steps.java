import org.junit.jupiter.api.*;
import org.openqa.selenium.*;
import org.openqa.selenium.chrome.ChromeDriver;
import org.openqa.selenium.support.ui.*;
import java.time.Duration;

// Step Definitions for: Login to Application
// URL: https://qa.trustonic-alps.com/login

public class StepDefinitions {
    WebDriver driver;

    @BeforeEach
    void setUp() {
        driver = new ChromeDriver();
        driver.manage().timeouts().implicitlyWait(Duration.ofSeconds(10));
        driver.get("https://qa.trustonic-alps.com/login");
    }

    @AfterEach
    void tearDown() { driver.quit(); }

    @Test
    void URL() {
        driver.get("https://qa.trustonic-alps.com/login");
    }

    @Test
    void username_input_field() {
        driver.findElement(By.name("username input field")).sendKeys("anitha.amala");
    }

    @Test
    void password_input_field() {
        driver.findElement(By.name("password input field")).sendKeys("Trustonic@$20");
    }

    @Test
    void domain_input_field() {
        driver.findElement(By.name("domain input field")).sendKeys("qa_automation");
    }

    @Test
    void login_button() {
        driver.findElement(By.xpath("//*[contains(text(),\"login button\")]")).click();
    }

    @Test
    void login_success_message() {
        Assertions.assertTrue(driver.findElement(By.xpath("//*[contains(text(),\"login success message\")]")).isDisplayed());
    }

}