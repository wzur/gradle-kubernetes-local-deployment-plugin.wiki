This project started as an effort to learn more about Gradle internals.

It is a by-product of a take-home task during a recruitment process, which asked to start a local Kubernetes service, and I liked [Kind] the most. Another motivation was to understand some of the Gradle internals, such as convention plugins and the `buildSrc` or `build-logic` folders I had seen in other Gradle projects.

As a side note, after the first version of the plugin had been created, I watched [Casey Muratori](https://www.youtube.com/watch?v=8xBJPa_480Q) on [The Pragmatic Engineer](https://www.youtube.com/@pragmaticengineer). In that interview, Casey talks about understanding the internals of hardware, how learning to read assembly code can help, and how satisfying that can be. I had exactly that feeling about Gradle.

So, if you want to follow in my footsteps, here it is. From one beginner to another.

## Gradle documentation

It will come as no surprise that I started with the [Gradle User Manual]. The main reason was that there was much more for me to learn than just how to write a Gradle plugin. In other words, I had never read it properly before taking on this project, so if you haven't done so, just do it at your own pace.

From a Gradle plugin author's point of view, the most interesting material is in the [Creating Plugin] section:

- The [Pre-compiled Script Plugins] page explains those _magic_ convention plugins I saw in `buildSrc` or `build-logic` folders in a Gradle project at work,
- [Binary Plugin] and all pages after that in the [Creating Plugin] section show how to write one.

The [Intermediate Tutorial] also has a very interesting [Writing Plugins] page, which is a much shorter version of the above, and it ends with a link to the [Creating Plugin] page.

The [Advanced Tutorial] is all about writing a binary plugin.

Another topic I wanted to learn about was how sharing the build logic works, and there are two main entries:

- The [Sharing Build Logic] page explains what `buildSrc` is and how it is special for Gradle.
- The [Composite Builds] page talks about composite builds and how they can be used to share build logic the same way as `buildSrc` does.

> [!TIP]
> Composite builds since Gradle 9 are the [recommended way][Composite Builds Recommendation] to structure and share custom build logic across projects. That guidance was a really good catch, deeply buried in the [Best Practices] index.

## Gradle project structure

The structure of <https://github.com/wzur/gradle-kubernetes-local-deployment-plugin> came directly from the Gradle `init` task, as described in the [Initializing the Project] documentation page in [Advanced Tutorial]:

```shell
gradle init --type kotlin-gradle-plugin  --dsl kotlin
```

This created a basic structure and the first dummy implementation of a plugin. My next step was to configure shared build logic. For that, I generated another project with the help of Gradle `init`:

```shell
gradle init --type kotlin-application  --dsl kotlin --split-project --incubating
```

The trick was to use the `--incubating` argument to get Gradle to create a `build-logic` composite build instead of a `buildSrc` folder. Once I had that, I simply copied the `build-logic` folder to the plugin project and copied a fragment of Kotlin DSL from `settings.gradle.kts` in the root folder to the same file in the plugin project:

```kotlin
pluginManagement {
    // Include 'plugins build' to define convention plugins.
    includeBuild("build-logic")
}
```

After that, the Kotlin application skeleton was deleted.

Strictly speaking, the use of shared build logic **is** overkill, but I wanted to learn that feature, and I have an ambition to create another plugin, this time for [Colima].

There is not much difference between `buildSrc` and `build-logic`. As the Gradle documentation says:

> Ideally, there would be no difference between using `buildSrc` and an included build, as `buildSrc` is intended to behave like an implicitly available included build. However, due to historical reasons, these subtle differences still exist. As this changes, this recommendation may be revised in the future. For now, these differences can introduce confusion.

See [Gradle recommendation][Composite Builds Recommendation] for more details.

## Convention plugins

These plugins contain the common configuration and logic for Gradle and its plugins. They are basically your `build.gradle(.kts)` files, with more fancy names, because you would use these names as the identifier of the convention plugin.

You want to use Java 21 with Kotlin? Bang, add:

```kotlin
kotlin {
    jvmToolchain(21)
}
```

to a convention plugin for the Gradle Kotlin plugin, and use that plugin consistently throughout subprojects instead of using the `subprojects` or `allprojects` blocks.

In the context of the [Kind] Gradle plugin, I've created [buildlogic.kotlin-gradle-plugin-conventions.gradle.kts], which acts as defaults (or at least I would call it that way, instead of convention) and is then applied in the plugin subproject. The identifier of that convention plugin is its basename, like this:

```kotlin
plugins {
    // (...)
    id("buildlogic.kotlin-gradle-plugin-conventions")
}
```

see <https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/gradle-kind-plugin/build.gradle.kts#L12>.

That way, the common parts are easier to manage, and you would not need to copy and paste configuration if another plugin subproject were added to the same repository.

> [!NOTE]
> As I stated elsewhere, there is just one plugin project for now, so that setup is overkill for this repository. However, you can apply the same concept to the configuration of a Java plugin for an application, and that is why `gradle init` for a Kotlin or Java application makes good use of it. For more information, see [Pre-compiled Script Plugins].

## Use of external plugins in your project

Another use-case I wanted to try was a shared configuration of an external Gradle plugin. I chose [Spotless Gradle Plugin]. There was nothing particularly special about it. I just liked the idea of formatting the code, so it actually does something meaningful.

The configuration for Spotless is in [buildlogic.spotless-conventions.gradle.kts]. I wanted this plugin to be applied automatically by all my plugin subprojects, so I've added it to the [buildlogic.kotlin-gradle-plugin-conventions.gradle.kts](https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/build-logic/src/main/kotlin/buildlogic.kotlin-gradle-plugin-conventions.gradle.kts#L15). I don't want to cover configuration for Spotless here because it is outside the scope of this document. Please take a look at the [Spotless Gradle Plugin] page and read its documentation.

> [!NOTE]
> The trick with `configureKotlinCommon` came from GitHub Copilot. All I wanted was to avoid code duplication, and I learned something new!

One sticky point was that I wanted Spotless to be applied to the `build-logic` itself. I learned the hard way that you cannot apply the [pre-compiled plugin][Pre-compiled Script Plugins] (like my convention plugins) to the project it is defined in. So there is some code duplication, but I don't really know how to avoid it.

Another problem I ran into was how to apply a Gradle plugin in a shared build logic project with [Version Catalogs]. Normally I would add an entry in `gradle/libs.versions.toml` in the `[plugins]` section and use it like this:

```kotlin
plugins {
    // (...)

    // apply spotless plugin to itself
    alias(libs.plugins.spotless)
}
```

but it didn't work. Instead, you have to add an entry in `[libraries]`, like a normal library dependency:

```toml
[versions]
spotless-gradle-plugin = "8.10.2"

[libraries]
spotless-gradle-plugin = { module = "com.diffplug.spotless:com.diffplug.spotless.gradle.plugin", version.ref = "spotless-gradle-plugin" }
```

and subsequently declare it as an implementation dependency in the `build-logic` [build.gradle.kts](https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/build-logic/build.gradle.kts#L25):

```kotlin
dependencies {
    // (...)
    implementation(libs.spotless.gradle.plugin)
}
```

This makes it possible to use the Spotless plugin in the [buildlogic.spotless-conventions.gradle.kts](https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/build-logic/src/main/kotlin/buildlogic.spotless-conventions.gradle.kts#L8) convention plugin:

```kotlin
plugins {
    id("com.diffplug.spotless")
}
```

This is automatically documented when a plugin is published in the [Gradle Plugin Portal], and you can take a look at the Spotless plugin page at <https://plugins.gradle.org/plugin/com.diffplug.spotless> to see an example of it. Scroll to the bottom of that page to the `See also` section, and expand `Adding the plugin to build logic for usage in precompiled script plugins`.

For that matter, here is a copy of the same instructions of version `0.1.1` of the plugin from this repository (see <https://plugins.gradle.org/plugin/io.github.wzur.gradle.kind>):

> Add this plugin as a dependency to `<convention-plugins-build>/build.gradle(.kts)`:
> ```kotlin
> dependencies {
>   implementation("io.github.wzur.gradle.kind:io.github.wzur.gradle.kind.gradle.plugin:0.1.1")
> }
> ```
>
> It can then be applied in the precompiled script plugin:
> ```kotlin
> plugins {
>   id("io.github.wzur.gradle.kind")
> }
> ```

I used more external plugins, but Spotless was first, so it has been described in more detail.

## Development of a binary plugin

Everything described to this point was created to support the actual plugin development. It served its own purpose, but I wanted to learn how to write a binary plugin in Kotlin.

I had a general idea about the tasks my plugin should have, like one to start [Kind], another one to stop it, maybe one to create a Kind configuration file, and so on. Apart from that, I wanted to configure that new plugin with a custom DSL, which would resemble something like this:

```kotlin
kind {
    name = "my-local-kubernetes-cluster"
    nodePorts = [X, Y, Z]
    dockerHub()
    cacheRegistry("internal") {
        // configuration for a cache of a Docker registry
    }
}
```

Nothing groundbreaking, in fact `cacheRegistry` was modelled after `repositories` DSL, `dockerHub` took after `mavenCentral`, and `nodePorts` was implemented before I learned about [cloud-provider-kind].

### Anatomy of a binary plugin

The best sources of information about the development of a binary plugin are [Creating Plugin], [Writing Plugins], [Advanced Tutorial], and [Introduction to Plugins]. You will be much better off taking a break here and reading some of these pages, at the very least the last one.

So, with the knowledge from these docs, the main entry in the project's binary plugin is [KindPlugin class]:

```kotlin
/** A Gradle plugin to create a local Kubernetes cluster using Kind. */
class KindPlugin : Plugin<Project> {
    override fun apply(project: Project) {
        // method content removed for brevity
    }
}
```

A reader with an eagle eye will notice this file has been created by the Gradle `init` task.

Inside the `apply` method, I've defined some tasks, as per initial requirements, for example, here is the one for [starting Kind](https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/gradle-kind-plugin/src/main/kotlin/io/github/wzur/gradle/kind/KindPlugin.kt#L68-L88):

```kotlin
        val startKind: TaskProvider<StartKindTask> =
          project.tasks.register("startKind", StartKindTask::class.java) {
              group = KIND_GRADLE_TASK_GROUP
              description = "Starts a Kind cluster, create one if it doesn't exist"

              dependsOn(prepareKindConfig)
              // Bind extension values to task properties
              kindBinary.convention(extension.kindBinary)
              clusterName.convention(extension.clusterName)
              kubernetesVersion.convention(extension.kubernetesVersion)
              kindConfigFile.convention(prepareKindConfig.flatMap { it.kindConfigFile })
              kubeConfigFile.convention(extension.kubeConfigFile)
              dockerRegistries.convention(extension.mirrorDockerRegistries)
              dockerRegistriesInput.convention(extension.mirrorDockerRegistries.map { it.toMap() })
              nodePorts.convention(extension.nodePorts.map { it })
              if (extension.cloudProviderKind.isRequested()) {
                  cloudProviderKindBinary.convention(extension.cloudProviderKind.binary)
                  cloudProviderKindPidFile.convention(cloudProviderKindPidFileLocation)
              }
              outputs.upToDateWhen { false }
          }
```

It is relatively short because [another class][StartKindTask class] does the actual work. Here it simply configures that [StartKindTask class], passing configuration from the plugin extension. It shows the new, or perhaps just newer, internal API to define a new task (`project.tasks.register("taskName")`, instead of `project.task("taskName")`) and it saves the created Gradle task in a variable so it can be used elsewhere, just like the `prepareKindConfig` variable was used to define the dependency between starting Kind and preparing the configuration file for it.

I'm sure you noticed all these `X.convention()` in the code. This is Gradle's way to [initialise variables in a (very) lazy way][Lazy vs Eager Evaluation]. The goal there is to calculate values only when they are needed, and when you use `convention()` method, it passes not a value, but a piece of code to get that later. If I had used `X.set()`, every required value would have been calculated too early, most likely.

Other tasks work similarly, and I'm going to leave you to explore them on your own.

### Task classes

As mentioned earlier, most of the tasks defined in the [KindPlugin class] are implemented in dedicated classes. [StartKindTask class] implements the `startKind` task, for example. Let's take a closer look at that class.

The main issue I had with that particular task implementation was that it needed to execute multiple system commands. My goal was to make it [repeated or retried as often as necessary without causing unintended effects][Idempotence], so it needs to check if:

- the cluster has been started already, because Kind will fail if asked to start a cluster with the same name again.
- mirror Docker registries have been started already, for the same reason.

And so on. In other words, it cannot just extend the [Exec] class in the `org.gradle.api.tasks` package.

So instead it extends the [DefaultTask] class. For more on implementing custom tasks, see Gradle's [Implementing Custom Tasks] guide. It also asks Gradle to provide an instance of [ExecOperations]. That allowed me to create the [runCommand](https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/gradle-kind-plugin/src/main/kotlin/io/github/wzur/gradle/kind/task/StartKindTask.kt#L330) method, which, as far as I understand, works the same way as an object of the [Exec] class would have done. Gradle's [Services and Service Injection] guide explains how this service is injected and used.

There is another implementation for starting system commands in the [CommandRunner class], but that's another story, which does not really belong here. Needless to say, having two implementations is not ideal...

Another interesting point to mention is how [object properties](https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/gradle-kind-plugin/src/main/kotlin/io/github/wzur/gradle/kind/task/StartKindTask.kt#L33-L51) have been defined.

Firstly, they are annotated with `@get:Input`, `@get:OutputFile` or similar annotations (I just discovered writing this paragraph `get:` means annotate only the Java getter). This helps Gradle to decide which properties it should consider when it checks if a task is up to date.

Let's take the [nodePorts](https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/gradle-kind-plugin/src/main/kotlin/io/github/wzur/gradle/kind/task/StartKindTask.kt#L47) property as an example. Let's say a Kind cluster has already been started with `gradle startKind`. Gradle keeps track of that and, regardless of the [StartKindTask class] implementation, it won't start the task again if all properties stay as they were. But if I wanted to change the node ports, Gradle would notice and run the code in the [StartKindTask class] with a new list of ports to configure.

Secondly, the types are like `Property<String>` or `RegularFileProperty` and so on. This is how lazy configuration is implemented. Quoting the Gradle documentation:

> Gradle has the concept of lazy configuration, which allows task inputs and outputs to be referenced before they’re actually set. This is done via a `Property` class type.

You can see an example of this in [processing of defined ports to configure for the Kind cluster](https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/gradle-kind-plugin/src/main/kotlin/io/github/wzur/gradle/kind/task/StartKindTask.kt#L276), which iterates through the list of ports.

Another quotation:

> One advantage of this mechanism is that you can link the output file of one task to the input file of another, all before the filename has even been decided. The `Property` class also knows about which task it’s linked to, so using inputs and outputs in this way enables Gradle to automatically add the required task dependency.

An example of that is in [configuring the location of the Kind configuration file](https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/gradle-kind-plugin/src/main/kotlin/io/github/wzur/gradle/kind/KindPlugin.kt#L78) from the output of the `prepareKindConfig` task. It also means setting an [explicit dependency](https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/gradle-kind-plugin/src/main/kotlin/io/github/wzur/gradle/kind/KindPlugin.kt#L73) between `startKind` and `prepareKindConfig` is not needed, actually.

For more information about annotations, lazy initialisation, and other interesting stuff, see the [Implementing Custom Tasks] page. It is long but packed with information.

### Plugin extension

So far I have covered the infrastructure of the [Kind] Gradle project (convention plugins), the plugin itself, and now it is time for its DSL. For whatever reason, Gradle calls it [Plugin Extensions]. That plugin's DSL is what allows you, as a plugin user, to configure its behaviour, set different values from its defaults (erm - well, conventions).

The plugin DSL is described in the plugin's [README] file, and I'm not going to duplicate that information here. The root element of its DSL is named after the tool it uses, which is simply `kind`, and that name is [defined in the KindPlugin](https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/gradle-kind-plugin/src/main/kotlin/io/github/wzur/gradle/kind/KindPlugin.kt#L24-L28) class.

#### Simple values in extensions

Gradle makes it straightforward to create a Kotlin class for an extension. You don't have to implement much: an abstract class with abstract properties is enough, and Gradle provides their implementations on demand. Take a look at the [KindExtension class]:

```kotlin
abstract class KindExtension @Inject constructor(objects: ObjectFactory) {
    // (...)

    abstract val clusterName: Property<String>
    abstract val kubernetesVersion: Property<String>

    // (...)
}
```

There are really no implementation details, as Gradle provides everything needed based on the properties. You can see that it uses the `Property` class for lazy initialisation, just like tasks do. The property names become part of the `kind` DSL, which is why you can configure it like this:

```kotlin
kind {
    clusterName = "test-cluster"
    kubernetesVersion = "1.36.1"
}
```

It looks easy enough. Any other simple properties look the same. But I wanted more.

#### Compound values in extensions

[cloud-provider-kind] is great, and I wish I knew about it sooner. It automatically configures access to the [Kubernetes Services] of [LoadBalancer] type. That makes use of `nodePorts` obsolete, more or less. I typically used [NodePort] type for testing Kubernetes deployments locally with Kind. There is no need for that with [cloud-provider-kind].

So.

I needed configuration for a new tool, and that configuration was more or less the same as for `kind` binary itself. I needed the location of that binary, its version, and something to tell the plugin if `cloud-provider-kind` should be started in the first place.

It works in a very similar way as with the root `kind` block. There is the [CloudProviderKind class], which defines required simple values with Gradle's `Property` class, for lazy initialisation:

```kotlin
abstract class CloudProviderKind @Inject constructor(objects: ObjectFactory) {
    /** The path to the cloud-provider-kind binary. A user-set value overrides the version-based convention. */
    abstract val binary: Property<String>

    /** The version of cloud-provider-kind to download. If not set, uses the `cloud-provider-kind` command. */
    abstract val version: Property<String>

    // (...)
}
```

and that is wired into the `kind` block with a [little help](https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/gradle-kind-plugin/src/main/kotlin/io/github/wzur/gradle/kind/extension/KindExtension.kt#L50) of [ObjectFactory], like that:

```kotlin
    val cloudProviderKind: CloudProviderKind = objects.newInstance(CloudProviderKind::class.java)
```

An instance of the [ObjectFactory] has to be injected into your extension as a [constructor parameter](https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/gradle-kind-plugin/src/main/kotlin/io/github/wzur/gradle/kind/extension/KindExtension.kt#L21):

```kotlin
abstract class KindExtension @Inject constructor(objects: ObjectFactory)
```

It is a little bit more complicated than simple values but still straightforward. An example of using the `cloudProviderKind` extension in your build script would be:

```kotlin
kind {
    cloudProviderKind {
        version = "0.11.1"
    }
}
```

But I wanted even more!

#### Collections in extensions

During plugin testing, I quickly realised it would be useful to cache all Docker images downloaded by Kind clusters on my laptop. Initially, I would start a cluster, which would download a Postgres image for a test deployment. After a while I would destroy the cluster and start a new one. Downloading that image took about 30 seconds, I measured! _Downloading_ the same image from a local cache with checking the Docker Hub if it was still fresh took just 3 seconds. I knew about [Local Registry] and decided to implement that approach in the plugin. I don't want to duplicate information from that page, so please read it if you are curious about how it works.

Armed with the knowledge from the [Gradle collection] page, I decided I needed a Gradle collection to define a list of Docker registries for caching downloaded images, and I settled on [named object container]. The [MirrorDockerRegistry] class implements the DSL for Gradle, but how do I wire it into the `kind` DSL?

You have to create a [container-like property](https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/gradle-kind-plugin/src/main/kotlin/io/github/wzur/gradle/kind/extension/KindExtension.kt#L47).

```kotlin
    val mirrorDockerRegistries: MirrorDockerRegistries = MirrorDockerRegistries(objects)
    fun mirrorDockerRegistries(action: Action<in MirrorDockerRegistries>) = action.execute(mirrorDockerRegistries)
```

As you can see, [KindExtension class] uses [MirrorDockerRegistries](https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/gradle-kind-plugin/src/main/kotlin/io/github/wzur/gradle/kind/extension/MirrorDockerRegistry.kt#L50-L107), instead of [NamedDomainObjectContainer]. In fact, it would have been [NamedDomainObjectContainer], had I not wanted to add some helper functions inside `mirrorDockerRegistries` DSL.

The Gradle documentation includes an example of a [named object container]:

```kotlin
interface Person : Named {

}

abstract class MyPluginExtensionNamedDomainObjectContainer {
    // Define a named domain object container to hold Person objects
    abstract val people: NamedDomainObjectContainer<Person>

    fun people(action: Action<in NamedDomainObjectContainer<Person>>) = action.execute(people)
}
```

So again, why I haven't done just that? Let's take a look at that additional `MirrorDockerRegistries` class:

```kotlin
class MirrorDockerRegistries(objects: ObjectFactory) : Iterable<MirrorDockerRegistry> {

    private val container: NamedDomainObjectContainer<MirrorDockerRegistry> =
      objects.domainObjectContainer(MirrorDockerRegistry::class.java)

    fun dockerHub(): NamedDomainObjectProvider<MirrorDockerRegistry> =
      container.register(
        "docker.io",
        Action<MirrorDockerRegistry> {
            registryUrl.set("https://registry-1.docker.io")
            aliases.add("registry-1.docker.io")
        },
      )

    /*
     * This overload is used by Groovy DSL.
     */
    fun register(
      name: String,
      action: Action<in MirrorDockerRegistry>,
    ): NamedDomainObjectProvider<MirrorDockerRegistry> = container.register(name, action)

    fun register(
      name: String,
      configure: Closure<*>,
    ): NamedDomainObjectProvider<MirrorDockerRegistry> =
      container.register(name) {
          configure.delegate = this
          configure.resolveStrategy = Closure.DELEGATE_FIRST
          configure.call()
      }

    /*
     * This overload gives Kotlin DSL a receiver-style lambda.
     *
     * @JvmName avoids a JVM signature clash with the Action overload.
     */
    @JvmName("registerWithKotlinConfiguration")
    fun register(
      name: String,
      configure: MirrorDockerRegistry.() -> Unit,
    ): NamedDomainObjectProvider<MirrorDockerRegistry> = container.register(name, configure)

    /*
     * This overload gives Kotlin DSL a receiver-style lambda.
     */
    fun register(name: String): NamedDomainObjectProvider<MirrorDockerRegistry> = container.register(name)

    fun named(name: String): NamedDomainObjectProvider<MirrorDockerRegistry> = container.named(name)

    fun configureEach(action: Action<in MirrorDockerRegistry>) {
        container.configureEach(action)
    }

    override fun iterator(): Iterator<MirrorDockerRegistry> = container.iterator()

    fun isNotEmpty(): Boolean = container.isNotEmpty()
}
```

There you have the `container` property of [NamedDomainObjectContainer] type, but why `MirrorDockerRegistries` looks like an example of the [decorator pattern][Decorator pattern]? Except it is really the [adapter pattern][Adapter pattern].

Well.

Because of the [dockerHub](https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/gradle-kind-plugin/src/main/kotlin/io/github/wzur/gradle/kind/extension/MirrorDockerRegistry.kt#L55) method. That did complicate a thing or two.

It turns out, if Gradle smells just a whiff of the [NamedDomainObjectContainer] interface, it replaces my class with [NamedDomainObjectContainer] object at runtime. Remember when I wrote earlier _everything needed is provided by Gradle_? Well, it really does do that, and it is very thorough at it. I tried to extend `NamedDomainObjectContainer<MirrorDockerRegistry>`. Nope. I tried to implement the `NamedDomainObjectContainer` interface and use [decorator pattern]. Still nothing. Gradle complained `dockerHub` was not defined in  `NamedDomainObjectContainer`.

An experienced Kotlin developer would ask why I didn't use [Kotlin Extensions]. While it worked with Kotlin DSL, it did not with Gradle DSL. In the end I had to extend the [Iterable] interface and replicate all required methods from [NamedDomainObjectContainer].

For example, [isNotEmpty](https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/gradle-kind-plugin/src/main/kotlin/io/github/wzur/gradle/kind/extension/MirrorDockerRegistry.kt#L106) is used in [debugKind task](https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/gradle-kind-plugin/src/main/kotlin/io/github/wzur/gradle/kind/KindPlugin.kt#L186), you might want to use [named](https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/gradle-kind-plugin/src/main/kotlin/io/github/wzur/gradle/kind/extension/MirrorDockerRegistry.kt#L98) to search for registry by name, [register](https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/gradle-kind-plugin/src/main/kotlin/io/github/wzur/gradle/kind/extension/MirrorDockerRegistry.kt#L96) is part of standard DSL, and so on.

This is not ideal, to say the least. [NamedDomainObjectContainer] provides methods that plugin users expect to find in my DSL block, which I have not implemented, yet.

Regardless of all these problems, I got the desired result. You can configure the caching Docker registries like this:


```kotlin
kind {
    mirrorDockerRegistries {
        dockerHub()
        register("gcr.io")
    }
}
```

> [!NOTE]
> The naming is a little bit misleading here, mirror vs caching, but it does the job. I will fix that later.
>
> Maybe.

#### Private values in extensions

There is something odd about the [CloudProviderKind class] in the context of Gradle's recommendation to initialise everything lazily. It has the [`requested` attribute](https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/gradle-kind-plugin/src/main/kotlin/io/github/wzur/gradle/kind/extension/CloudProviderKind.kt#L16) which is **not** lazily initialised. And on top of that, it is a private attribute:

```kotlin
abstract class CloudProviderKind @Inject constructor(objects: ObjectFactory) {
    // (...)
    private var requested = false
    internal fun request() {
        requested = true
    }
    internal fun isRequested(): Boolean = requested
    // (...)
}
```
Here is an explanation. My requirement was that [cloud-provider-kind] should be used only when `cloudProviderKind` is present in the `kind` DSL block. So it is a plain switch, which is not used directly by the Gradle user. Instead, when `cloudProviderKind` is present, with another clever trick, the [switch is flipped](https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/gradle-kind-plugin/src/main/kotlin/io/github/wzur/gradle/kind/extension/KindExtension.kt#L62):

```kotlin
abstract class KindExtension @Inject constructor(objects: ObjectFactory) {
    fun cloudProviderKind(action: Action<in CloudProviderKind>) {
        cloudProviderKind.request()
        action.execute(cloudProviderKind)
    }
}
```

I can offer little explanation of the `Action` interface at the moment. I understand intuitively what it does, but not exactly how - perhaps an indication I should start reading Kotlin documentation now. In any case, rather than immediately passing the `cloudProviderKind` object to the action, the `cloudProviderKind` method flips the switch first and then executes the action. The tool is [configured](https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/gradle-kind-plugin/src/main/kotlin/io/github/wzur/gradle/kind/KindPlugin.kt#L83-L86):

```kotlin
if (extension.cloudProviderKind.isRequested()) {
  cloudProviderKindBinary.convention(extension.cloudProviderKind.binary)
  cloudProviderKindPidFile.convention(cloudProviderKindPidFileLocation)
}
```

and subsequently [not ignored](https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/gradle-kind-plugin/src/main/kotlin/io/github/wzur/gradle/kind/task/StartKindTask.kt#L171-L173).

```kotlin
if (!cloudProviderKindBinary.isPresent) {
    return
}
```

## On-demand binaries

Apart from learning about Gradle's internals, I also wanted to try AI-assisted coding. Since I was already using [VS Code], [GitHub Copilot] was a natural choice.

> [!NOTE]
> GitHub Copilot is free for 200 credits each month. That's plenty for me! But don't tell anyone I have no idea what 200 credits means :-D

But what should I ask Copilot to do?! It turned out I had a feature in mind that I wanted quickly: the plugin should download a specific version of [Kind] or [cloud-provider-kind] on demand if the corresponding binary was not already present.

Let's take a [look at the `kind`](https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/gradle-kind-plugin/src/main/kotlin/io/github/wzur/gradle/kind/KindPlugin.kt#L32-L343) binary:

```kotlin
class KindPlugin : Plugin<Project> {
    override fun apply(project: Project) {
        // (...)
        extension.kindBinary.convention(
            extension.version.map { version -> BinaryDownloader().resolveKindBinary(version, KIND_DEFAULT_BINARY) }
        )
    }
}
```

The `binary` attribute is lazily initialised by the [BinaryDownloader class], which was created by the AI agent.

Initially Copilot wired that class in each task. For example, it modified  the `kindBinary` of [StartKindTask class], which worked but was not easy to maintain going forward. Unfortunately, Copilot did not recognise that `StartKindTask`'s `kindBinary` was initialised from the extension, as was the corresponding property in each other task. Luckily, it was not hard to solve that with an additional prompt.

> [!NOTE]
> Lesson learned: agents are smart, but they assume a lot, so you gotta give them really good and precise instructions!

I'm not going to explain the [BinaryDownloader class], since I didn't write it. I understand what it does, but I haven’t spent time improving it. Perhaps later.

## (Another) Disclaimer

As my ongoing effort to start using AI agents, proofreading, management of the [References](#references) section, occasional translation from Pinglish to English, and auditing links have been outsourced to [GitHub Copilot]. I've been forced (well, kind of) to use [VS Code] for authoring, for IntelliJ IDEA constantly suggested the whole sentences (well - I just fixed that!), which was not the point of this exercise. I'm not a native English speaker, you see, and working with any Technical Writer, even with Copilot, helps to avoid a lot of silly mistakes.

> [!NOTE]
> IntelliJ is much better at catching spelling mistakes, at least in my personal setup. I use it for my own proofreading.

> [!NOTE]
> Pinglish is a term coined by a Polish writer [Melchior Wańkowicz](https://en.wikipedia.org/wiki/Melchior_Wa%C5%84kowicz), to describe how Polish immigrants would mix Polish and English.

Take a look at the following files if you are interested in Copilot configuration:

- [wiki-page-link-audit](./.github/skills/wiki-page-link-audit/SKILL.md) skill, it checks if links are still valid and still in use
- [wiki-proofreading](./.github/skills/wiki-proofreading/SKILL.md) skill, which checks spelling, English grama, and so on
- [wiki-reference-section](./.github/skills/wiki-reference-section/SKILL.md) skill, it manages the `References` section below, because it grew to a really huge size!
- [wiki-final-check](./.github/skills/wiki-final-check/SKILL.md) skill, to One Skill to rule them all!
- [copilot-instructions](./.github/copilot-instructions.md), general configuration for Copilot.

If you have questions, drop me a line.

Thank you from the mountain! _I couldn't resist adding some Pinglish on purpose!_

W.

## References

* [Adapter pattern] - Wikipedia article describing the adapter design pattern.
* [Advanced Tutorial] - Gradle's tutorial focused on building a binary plugin.
* [Best Practices] - Gradle recommendations and guidance for structuring builds effectively.
* [Binary Plugin] - Gradle documentation covering the advanced binary plugin model.
* [BinaryDownloader class] - Plugin class used to resolve binaries for the Kind tools.
* [buildlogic.kotlin-gradle-plugin-conventions.gradle.kts] - shared convention plugin that defines the common Kotlin and Gradle configuration for the plugin project.
* [buildlogic.spotless-conventions.gradle.kts] - convention plugin that applies Spotless formatting to Gradle subprojects.
* [cloud-provider-kind] - A Kubernetes cloud-provider implementation for Kind that enables a local cloud-controller-manager environment for testing provider behavior.
* [CloudProviderKind class] - Gradle extension for configuring `cloud-provider-kind`.
* [Colima] - A lightweight container runtime for macOS and Linux used to run local containers and Kubernetes tooling.
* [CommandRunner class] - Utility class for running system commands.
* [Composite Builds] - Gradle documentation on composite builds and sharing build logic across projects.
* [Composite Builds Recommendation] - Gradle's recommendation to favor composite builds for structuring and sharing custom build logic.
* [Creating Plugin] - Gradle documentation covering the advanced plugin model and plugin authoring concepts.
* [Decorator pattern] - Wikipedia article describing the decorator design pattern.
* [DefaultTask] - Gradle API base class for custom task implementations.
* [Exec] - Gradle API task type for executing external processes.
* [ExecOperations] - Gradle service for running external processes from custom tasks.
* [GitHub Copilot] - AI coding assistant from GitHub.
* [Gradle collection] - Gradle documentation about collection types used to manage objects in build scripts and plugins.
* [Gradle Plugin Portal] - Searchable catalog of Gradle plugins published to the Gradle ecosystem.
* [Gradle User Manual] - Official Gradle documentation for users and build authors.
* [Idempotence] - Wikipedia article explaining the concept of idempotence.
* [Implementing Custom Tasks] - Gradle guide to implementing custom tasks, including tasks that extend `DefaultTask`.
* [Initializing the Project] - First step in the `Advanced Tutorial` of the Gradle documentation.
* [Intermediate Tutorial] - Gradle's introductory tutorial for learning the basics of a Gradle project.
* [Introduction to Plugins] - Gradle documentation explaining the plugin model and how plugins are applied in a build.
* [Iterable] - Java API documentation for the `Iterable` interface.
* [Kind] - A tool for running local Kubernetes clusters using Docker containers.
* [KindExtension class] - Plugin extension class that provides the `kind` DSL.
* [KindPlugin class] - Main class that implements the Gradle plugin entry point.
* [Kotlin Extensions] - Kotlin documentation explaining how extension functions and properties add functionality to existing types.
* [Kubernetes Services] - Kubernetes documentation describing how Services expose workloads inside a cluster.
* [Lazy vs Eager Evaluation] - Gradle documentation explaining lazy configuration and eager evaluation in build scripts and task properties.
* [LoadBalancer] - Kubernetes documentation covering the `LoadBalancer` Service type.
* [Local Registry] - Kind guide for configuring a local container image registry.
* [MirrorDockerRegistry] - Plugin class implementing the DSL for a mirrored Docker registry.
* [named object container] - Gradle documentation about managing named objects in a container for build logic.
* [NamedDomainObjectContainer] - Gradle API interface for managing named domain objects.
* [NodePort] - Kubernetes documentation covering the `NodePort` Service type.
* [ObjectFactory] - Gradle API factory for creating model objects and related types.
* [Plugin Extensions] - Gradle documentation explaining how to add an extension to a plugin.
* [Pre-compiled Script Plugins] - Gradle documentation about script plugins compiled ahead of time.
* [README] - Plugin README describing its user-facing DSL.
* [Services and Service Injection] - Gradle guide to available services and injecting them into custom types.
* [Sharing Build Logic] - Gradle documentation explaining what `buildSrc` is and why it is special.
* [Spotless Gradle Plugin] - A Gradle plugin that formats and enforces code style across Java, Kotlin, and other languages.
* [StartKindTask class] - Task implementation that starts a Kind cluster and wires it to the plugin extension.
* [Version Catalogs] - Gradle documentation for dependency and plugin version catalogs used across a build.
* [VS Code] - Code editor from Microsoft.
* [Writing Plugins] - Gradle documentation for writing and using Gradle plugins.

[Adapter pattern]: https://en.wikipedia.org/wiki/Adapter_pattern "Adapter pattern"
[Advanced Tutorial]: https://docs.gradle.org/current/userguide/part1_gradle_init_plugin.html "Advanced Tutorial"
[Best Practices]: https://docs.gradle.org/current/userguide/best_practices_index.html "Best Practices"
[Binary Plugin]: https://docs.gradle.org/current/userguide/binary_plugin_advanced.html "Binary Plugin"
[BinaryDownloader class]: https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/gradle-kind-plugin/src/main/kotlin/io/github/wzur/gradle/kind/util/BinaryDownloader.kt#L56-L224 "BinaryDownloader class"
[buildlogic.kotlin-gradle-plugin-conventions.gradle.kts]: https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/build-logic/src/main/kotlin/buildlogic.kotlin-gradle-plugin-conventions.gradle.kts "buildlogic.kotlin-gradle-plugin-conventions.gradle.kts"
[buildlogic.spotless-conventions.gradle.kts]: https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/build-logic/src/main/kotlin/buildlogic.spotless-conventions.gradle.kts "buildlogic.spotless-conventions.gradle.kts"
[cloud-provider-kind]: https://github.com/kubernetes-sigs/cloud-provider-kind "cloud-provider-kind"
[CloudProviderKind class]: https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/gradle-kind-plugin/src/main/kotlin/io/github/wzur/gradle/kind/extension/CloudProviderKind.kt#L9-L30 "CloudProviderKind class"
[Colima]: https://colima.run/ "Colima"
[CommandRunner class]: https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/gradle-kind-plugin/src/main/kotlin/io/github/wzur/gradle/kind/util/KindUtils.kt#L26-L51 "CommandRunner class"
[Composite Builds]: https://docs.gradle.org/current/userguide/composite_builds.html "Composite Builds"
[Composite Builds Recommendation]: https://docs.gradle.org/current/userguide/best_practices_structuring_builds.html#favor_composite_builds "Favor composite builds"
[Creating Plugin]: https://docs.gradle.org/current/userguide/plugin_introduction_advanced.html "Creating Plugin"
[Decorator pattern]: https://en.wikipedia.org/wiki/Decorator_pattern "Decorator pattern"
[DefaultTask]: https://docs.gradle.org/current/javadoc/org/gradle/api/DefaultTask.html "DefaultTask"
[Exec]: https://docs.gradle.org/current/javadoc/org/gradle/api/tasks/Exec.html "Exec"
[ExecOperations]: https://docs.gradle.org/current/javadoc/org/gradle/process/ExecOperations.html "ExecOperations"
[GitHub Copilot]: https://github.com/features/copilot "GitHub Copilot"
[Gradle collection]: https://docs.gradle.org/current/userguide/collections.html "Collections"
[Gradle Plugin Portal]: https://plugins.gradle.org/ "Gradle Plugin Portal"
[Gradle User Manual]: https://docs.gradle.org/current/userguide/userguide.html "Gradle User Manual"
[Idempotence]: https://en.wikipedia.org/wiki/Idempotence "Idempotence"
[Implementing Custom Tasks]: https://docs.gradle.org/current/userguide/implementing_custom_tasks.html "Implementing Custom Tasks"
[Initializing the Project]: https://docs.gradle.org/current/userguide/part1_gradle_init_plugin.html "Initializing the Project"
[Intermediate Tutorial]: https://docs.gradle.org/current/userguide/part1_gradle_init_project.html "Intermediate Tutorial"
[Introduction to Plugins]: https://docs.gradle.org/current/userguide/plugins.html "Introduction to Plugins"
[Iterable]: https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Iterable.html "Iterable"
[Kind]: https://kind.sigs.k8s.io/ "Kind"
[KindExtension class]: https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/gradle-kind-plugin/src/main/kotlin/io/github/wzur/gradle/kind/extension/KindExtension.kt#L21-L65 "KindExtension class"
[KindPlugin class]: https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/gradle-kind-plugin/src/main/kotlin/io/github/wzur/gradle/kind/KindPlugin.kt#L22-L204 "KindPlugin class"
[Kotlin Extensions]: https://kotlinlang.org/docs/extensions.html "Extensions"
[Kubernetes Services]: https://kubernetes.io/docs/concepts/services-networking/service/ "Kubernetes Services"
[Lazy vs Eager Evaluation]: https://docs.gradle.org/current/userguide/lazy_eager_evaluation.html "Lazy vs Eager Evaluation"
[LoadBalancer]: https://kubernetes.io/docs/concepts/services-networking/service/#loadbalancer "LoadBalancer"
[Local Registry]: https://kind.sigs.k8s.io/docs/user/local-registry/ "Local Registry"
[MirrorDockerRegistry]: https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/gradle-kind-plugin/src/main/kotlin/io/github/wzur/gradle/kind/extension/MirrorDockerRegistry.kt "MirrorDockerRegistry"
[named object container]: https://docs.gradle.org/current/userguide/collections.html#nameddomainobjectcontainer "Named object container"
[NamedDomainObjectContainer]: https://docs.gradle.org/current/javadoc/org/gradle/api/NamedDomainObjectContainer.html "NamedDomainObjectContainer"
[NodePort]: https://kubernetes.io/docs/concepts/services-networking/service/#type-nodeport "NodePort"
[ObjectFactory]: https://docs.gradle.org/current/javadoc/org/gradle/api/model/ObjectFactory.html "ObjectFactory"
[Plugin Extensions]: https://docs.gradle.org/current/userguide/part2_add_extension.html#header "Add an Extension"
[Pre-compiled Script Plugins]: https://docs.gradle.org/current/userguide/pre_compiled_script_plugin_advanced.html "Pre-compiled Script Plugins"
[README]: https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/gradle-kind-plugin/README.md "README"
[Services and Service Injection]: https://docs.gradle.org/current/userguide/service_injection.html "Services and Service Injection"
[Sharing Build Logic]: https://docs.gradle.org/current/userguide/sharing_build_logic_between_subprojects.html "Sharing Build Logic"
[Spotless Gradle Plugin]: https://github.com/diffplug/spotless/tree/main/plugin-gradle "Spotless Gradle Plugin"
[StartKindTask class]: https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/gradle-kind-plugin/src/main/kotlin/io/github/wzur/gradle/kind/task/StartKindTask.kt#L29-L347 "StartKindTask class"
[Version Catalogs]: https://docs.gradle.org/current/userguide/version_catalogs.html "Version Catalogs"
[VS Code]: https://code.visualstudio.com/ "Visual Studio Code"
[Writing Plugins]: https://docs.gradle.org/current/userguide/part7_writing_plugins.html "Writing Plugins"
