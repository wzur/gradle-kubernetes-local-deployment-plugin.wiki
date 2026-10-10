This project started as an effort to learn more about Gradle internals.

It is a by-product of a take-home task during a recruitment process, which asked to start a local Kubernetes service, and I liked [Kind] the most. Another motivation was to understand some of the Gradle internals, such as convention plugins and the `buildSrc` or `build-logic` folders I had seen in other Gradle projects.

As a side note, after the first version of the plugin had been created, I watched [Casey Muratori] on [The Pragmatic Engineer]. In that interview, Casey talks about understanding the internals of hardware, how learning to read assembly code can help, and how satisfying that can be. I had exactly that feeling about Gradle.

So, if you want to follow in my footsteps, here it is. From beginner to beginner.

## Gradle documentation

It will come as no surprise that I started with the [Gradle User Manual]. The main reason was that there was much more for me to learn than just how to write a Gradle plugin. In other words, I had never read it properly before taking on this project, so if you haven't done so, just do it at your own pace.

From the Gradle plugin author point of view, the most interesting material is in the [Creating Plugin] section:

- [Pre-compiled Script Plugins] page explains those _magic_ convention plugins I saw in `buildSrc` or `build-logic` folders in a Gradle project at work,
- [Binary Plugin] and all pages after that in the [Creating Plugin] section show how to write one.

The [Intermediate Tutorial] also has a very interesting [Writing Plugins] page, which is a much shorter version of the above, and it ends with a link to the [Creating Plugin] page.

The [Advanced Tutorial] is all about writing a binary plugin.

Another topic I wanted to learn about was how sharing the build logic works, and there are two main entries:

- [Sharing Build Logic] page explains what `buildSrc` is and how it is special for Gradle
- [Composite Builds] page talks about composite builds, and how it can be used to share build logic the same way as `buildSrc` does.

> [!TIP]
> Composite builds since Gradle 9 are the [recommended way](https://docs.gradle.org/current/userguide/best_practices_structuring_builds.html#favor_composite_builds) to structure and share custom build logic across projects. That link was a really good catch, deeply buried in [Best Practices] index.

## Gradle project structure

The structure of <https://github.com/wzur/gradle-kubernetes-local-deployment-plugin> came directly from Gradle `init` task, see [Initializing the Project](https://docs.gradle.org/current/userguide/part1_gradle_init_plugin.html) documentation page in [Advanced Tutorial]:

```shell
gradle init --type kotlin-gradle-plugin  --dsl kotlin
```

This creates a basic structure and a first dummy implementation of a plugin. When I got that, I wanted to use shared build logic. For that, I generated another project with the help of Gradle `init`:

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

Strictly speaking, the use of shared build logic **is** an overkill, but I wanted to learn that feature, and I have an ambition to create another plugin, this time for [Colima].

There is not much difference between `buildSrc` and `build-logic`. As Gradle docs said:

> Ideally, there would be no difference between using buildSrc and an included build, as buildSrc is intended to behave like an implicitly available included build. However, due to historical reasons, these subtle differences still exist. As this changes, this recommendation may be revised in the future. For now, these differences can introduce confusion.

See [Gradle recommendation](https://docs.gradle.org/current/userguide/best_practices_structuring_builds.html#favor_composite_builds) for more details.

## Convention plugins

These plugins are the main souce of consitency in a Gradle project. They are basically your `build.gradle(.kts)`, but it makes very easy to apply through-out subprojects. Instead of using `subprojects` or `allprojects` DSL.

In the context of [Kind] Gradle plugin, I've created [build-logic/src/main/kotlin/buildlogic.kotlin-gradle-plugin-conventions.gradle.kts](https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/main/build-logic/src/main/kotlin/buildlogic.kotlin-gradle-plugin-conventions.gradle.kts), which acts as a template (or at least I would call it that way, instead of convention) which is then applied in the plugin subproject, like this:

```kotlin
    id("buildlogic.kotlin-gradle-plugin-conventions")
```

see <https://github.com/wzur/gradle-kubernetes-local-deployment-plugin/blob/73dd6bfab176636dee60119c4ea6851a3f548f9f/gradle-kind-plugin/build.gradle.kts#L12>.

That way the common parts are easy to manage, and there is no need to copy&paste if there was another plugin in the same repository.

> [!NOTE]
> As I stated elsewhere, there is just one plugin project for now, so that setup is an overkill for this repository. However you can apply the same concept for configuration of a Java plugin for an application, and that's why `gradle init` for a Kotlin, or Java application, make a good use of it.

For more information, see [Pre-compiled Script Plugins].


## References

* [Advanced Tutorial] - Gradle's tutorial focused on building a binary plugin.
* [Best Practices] - Gradle recommendations and guidance for structuring builds effectively.
* [Binary Plugin] - Gradle documentation covering the advanced binary plugin model.
* [Casey Muratori] - Interview with software performance expert Casey Muratori on why performant code matters and why it is often ignored.
* [Colima] - A lightweight container runtime for macOS and Linux used to run local containers and Kubernetes tooling.
* [Composite Builds] - Gradle documentation on composite builds and sharing build logic across projects.
* [Creating Plugin] - Gradle documentation covering the advanced plugin model and plugin authoring concepts.
* [Gradle User Manual] - Official Gradle documentation for users and build authors.
* [Intermediate Tutorial] - Gradle's introductory tutorial for learning the basics of a Gradle project.
* [Kind] - A tool for running local Kubernetes clusters using Docker containers.
* [Pre-compiled Script Plugins] - Gradle documentation about script plugins compiled ahead of time.
* [Sharing Build Logic] - Gradle documentation explaining what `buildSrc` is and why it is special.
* [The Pragmatic Engineer] - YouTube channel by Gergely Orosz featuring interviews about software engineering, Big Tech, and startups.
* [Writing Plugins] - Gradle documentation for writing and using Gradle plugins.

[Advanced Tutorial]: https://docs.gradle.org/current/userguide/part1_gradle_init_plugin.html "Advanced Tutorial"
[Best Practices]: https://docs.gradle.org/current/userguide/best_practices_index.html "Best Practices"
[Binary Plugin]: https://docs.gradle.org/current/userguide/binary_plugin_advanced.html "Binary Plugin"
[Casey Muratori]: https://www.youtube.com/watch?v=8xBJPa_480Q "An interview with Casey Muratori"
[Colima]: https://colima.run/ "Colima"
[Composite Builds]: https://docs.gradle.org/current/userguide/composite_builds.html "Composite Builds"
[Creating Plugin]: https://docs.gradle.org/current/userguide/plugin_introduction_advanced.html "Creating Plugin"
[Gradle User Manual]: https://docs.gradle.org/current/userguide/userguide.html "Gradle User Manual"
[Intermediate Tutorial]: https://docs.gradle.org/current/userguide/part1_gradle_init_project.html "Intermediate Tutorial"
[Kind]: https://kind.sigs.k8s.io/ "Kind"
[Pre-compiled Script Plugins]: https://docs.gradle.org/current/userguide/pre_compiled_script_plugin_advanced.html "Pre-compiled Script Plugins"
[Sharing Build Logic]: https://docs.gradle.org/current/userguide/sharing_build_logic_between_subprojects.html "Sharing Build Logic"
[The Pragmatic Engineer]: https://www.youtube.com/@pragmaticengineer "The Pragmatic Engineer"
[Writing Plugins]: https://docs.gradle.org/current/userguide/part7_writing_plugins.html "Writing Plugins"
