plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
    id("kotlin-parcelize")
    kotlin("plugin.serialization") version "1.9.22"
    id("androidx.navigation.safeargs.kotlin")
}
android {
    namespace = "org.citra.citra_emu"
    compileSdk = 34
    defaultConfig {
        applicationId = "de.edremix.drmario"
        minSdk = 28
        targetSdk = 34
        versionCode = 412
        versionName = "1.1.2"
        ndk { abiFilters += "arm64-v8a" }
        buildConfigField("String", "GIT_HASH", "\"0ff3440-standalone\"")
        buildConfigField("String", "BRANCH", "\"Citra DrMario standalone\"")
    }
    compileOptions { sourceCompatibility = JavaVersion.VERSION_17; targetCompatibility = JavaVersion.VERSION_17 }
    kotlinOptions { jvmTarget = "17" }
    buildFeatures { viewBinding = true; buildConfig = true }
    androidResources { generateLocaleConfig = true; noCompress += "zip" }
    packaging { jniLibs.useLegacyPackaging = true }
    signingConfigs {
        create("localRelease") {
            storeFile = file(System.getenv("DRMARIO_KEYSTORE"))
            storePassword = System.getenv("DRMARIO_KEYPASS")
            keyAlias = "drmario"
            keyPassword = System.getenv("DRMARIO_KEYPASS")
            storeType = "PKCS12"
        }
    }
    buildTypes { release { isMinifyEnabled = false; isShrinkResources = false; signingConfig = signingConfigs.getByName("localRelease") } }
    flavorDimensions += "edition"
    productFlavors {
        create("bundled") {
            dimension = "edition"; applicationIdSuffix = ".complete"
            buildConfigField("boolean", "BUNDLED_ROM", "true")
            resValue("string", "standalone_app_name", "Dr. Mario")
        }
        create("importRom") {
            dimension = "edition"; applicationIdSuffix = ".importer"
            buildConfigField("boolean", "BUNDLED_ROM", "false")
            resValue("string", "standalone_app_name", "Dr. Mario Import")
        }
    }
    lint { abortOnError = false }
}
dependencies {
    implementation("androidx.recyclerview:recyclerview:1.3.2")
    implementation("androidx.activity:activity-ktx:1.8.2")
    implementation("androidx.fragment:fragment-ktx:1.6.2")
    implementation("androidx.appcompat:appcompat:1.6.1")
    implementation("androidx.documentfile:documentfile:1.0.1")
    implementation("androidx.lifecycle:lifecycle-viewmodel-ktx:2.7.0")
    implementation("androidx.slidingpanelayout:slidingpanelayout:1.2.0")
    implementation("com.google.android.material:material:1.9.0")
    implementation("androidx.core:core-splashscreen:1.0.1")
    implementation("androidx.work:work-runtime:2.9.0")
    implementation("org.ini4j:ini4j:0.5.4")
    implementation("androidx.swiperefreshlayout:swiperefreshlayout:1.1.0")
    implementation("androidx.navigation:navigation-fragment-ktx:2.7.6")
    implementation("androidx.navigation:navigation-ui-ktx:2.7.6")
    implementation("info.debatty:java-string-similarity:2.0.0")
    implementation("org.jetbrains.kotlinx:kotlinx-serialization-json:1.6.2")
    implementation("androidx.preference:preference-ktx:1.2.1")
    implementation("io.coil-kt:coil:2.5.0")
}
