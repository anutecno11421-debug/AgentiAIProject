import org.junit.jupiter.api.*;
import org.openqa.selenium.*;
import org.openqa.selenium.chrome.ChromeDriver;
import org.openqa.selenium.support.ui.*;
import java.time.Duration;

// Step Definitions for: Login Test Case
// URL: https://app.crudexpert.com/login

public class StepDefinitions {
    WebDriver driver;

    @BeforeEach
    void setUp() {
        driver = new ChromeDriver();
        driver.manage().timeouts().implicitlyWait(Duration.ofSeconds(10));
        driver.get("https://app.crudexpert.com/login");
    }

    @AfterEach
    void tearDown() { driver.quit(); }

    @Test
    void https___app_crudexpert_com_login() {
        driver.get("https://app.crudexpert.com/login");
    }

    @Test
    void username_input_field() {
        driver.findElement(By.name("username input field")).sendKeys("anitha.amala@dragonflytest.com");
    }

    @Test
    void password_input_field() {
        driver.findElement(By.name("password input field")).sendKeys("Testing@12345");
    }

    @Test
    void login_button() {
        driver.findElement(By.xpath("//*[contains(text(),\"login button\")]")).click();
    }

}