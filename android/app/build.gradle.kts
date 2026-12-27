plugins {
    alias(libs.plugins.android.application)
    alias(libs.plugins.kotlin.compose)
    alias(libs.plugins.kotlin.serialization)
    alias(libs.plugins.google.services) apply false
}

/** Reads the base URL for a variant and rejects anything that is not a well-formed HTTPS URL. */
fun apiBaseUrl(variant: String): String {
    val property = "climora.apiBaseUrl.$variant"
    val url = providers.gradleProperty(property).orNull?.trim().orEmpty()
    require(Regex("""https://[^\s"\\]+/""").matches(url)) {
        "$property must be an https:// URL that ends with /. Got: '$url'"
    }
    return url
}

// Each variant takes its own file from src/<variant>/google-services.json (never committed).
// The plugin is applied only when at least one file exists, so a fresh clone still builds.
val configuredFirebaseVariants = listOf("debug", "staging", "release")
    .filter { file("src/$it/google-services.json").exists() }

if (configuredFirebaseVariants.isNotEmpty()) {
    apply(plugin = libs.plugins.google.services.get().pluginId)

    // Variants without a file are built without Firebase configuration instead of failing.
    val unconfiguredTasks = listOf("debug", "staging", "release")
        .minus(configuredFirebaseVariants.toSet())
        .map { variant -> "process${variant.replaceFirstChar { it.uppercase() }}GoogleServices" }
        .toSet()
    tasks.configureEach {
        if (name in unconfiguredTasks) enabled = false
    }
}

android {
    namespace = "com.climora.app"
    compileSdk {
        version = release(37)
    }

    defaultConfig {
        applicationId = "com.climora.app"
        // Proposed values pending OD-18. See android/README.md.
        minSdk = 26
        targetSdk = 37
        versionCode = 1
        versionName = "0.1.0"
        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
    }

    buildTypes {
        debug {
            applicationIdSuffix = ".debug"
            buildConfigField("String", "API_BASE_URL", "\"${apiBaseUrl("debug")}\"")
        }
        release {
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro",
            )
            buildConfigField("String", "API_BASE_URL", "\"${apiBaseUrl("release")}\"")
            // No signing config on purpose: the release key is held outside the repository (OD-21).
        }
        create("staging") {
            initWith(getByName("release"))
            applicationIdSuffix = ".staging"
            // Signed with the local debug key so it can be installed for testing.
            signingConfig = signingConfigs.getByName("debug")
            buildConfigField("String", "API_BASE_URL", "\"${apiBaseUrl("staging")}\"")
        }
    }

    buildFeatures {
        compose = true
        buildConfig = true
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}

dependencies {
    implementation(platform(libs.compose.bom))
    implementation(libs.compose.ui)
    implementation(libs.compose.ui.tooling.preview)
    implementation(libs.compose.material3)

    implementation(libs.androidx.core.ktx)
    implementation(libs.androidx.activity.compose)
    implementation(libs.androidx.lifecycle.runtime.compose)
    implementation(libs.androidx.lifecycle.viewmodel.compose)
    implementation(libs.androidx.navigation.compose)

    implementation(libs.coroutines.android)
    implementation(libs.serialization.json)
    implementation(libs.okhttp)
    implementation(libs.retrofit)
    implementation(libs.retrofit.serialization)

    implementation(platform(libs.firebase.bom))
    implementation(libs.firebase.messaging)

    testImplementation(libs.junit)
    testImplementation(libs.coroutines.test)
    testImplementation(libs.okhttp.mockwebserver)

    androidTestImplementation(platform(libs.compose.bom))
    androidTestImplementation(libs.compose.ui.test.junit4)
    androidTestImplementation(libs.androidx.test.junit)
    androidTestImplementation(libs.androidx.test.runner)

    debugImplementation(libs.compose.ui.tooling)
    debugImplementation(libs.compose.ui.test.manifest)
}
